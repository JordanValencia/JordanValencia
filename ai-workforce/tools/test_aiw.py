"""Tests for aiw.py. Standard library only.

Run from the ai-workforce folder:  python -m unittest discover -s tools -v
Every test except the first two works on a temporary copy of the project, so the
real files are never changed.
"""
from __future__ import annotations

import http.server
import json
import shutil
import sys
import tempfile
import threading
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import aiw  # noqa: E402


def copy_project() -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="aiw-test-"))
    dest = tmp / "ai-workforce"
    shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns(
        "__pycache__", "runs", "STOP", "private", "*.pyc"))
    (dest / "runs").mkdir(exist_ok=True)
    return dest


def set_meta(path: Path, **changes) -> None:
    meta, body = aiw.parse_front_matter(path.read_text(encoding="utf-8"))
    meta.update(changes)
    path.write_text(aiw.dump_front_matter(meta, body), encoding="utf-8")


def task_path(repo_root: Path, tid: str) -> Path:
    return next((repo_root / "tasks").glob(f"{tid}-*.md"))


REPLY = """### Result
Report text.

### Verification
- The board has two M.2 slots - VERIFIED - https://example.org/manual

### Lessons
FACT: Example board has two M.2 slots | source: https://example.org/manual
LESSON: Search the manual PDF first | evidence: found the table in 2 minutes
- LESSON: <what would make this kind of task faster>

### Next
NEXT: Check the SATA lane sharing

### Escalation
ESCALATE: none
"""


class FrontMatterTests(unittest.TestCase):
    def test_roundtrip_keeps_values(self):
        meta = {"id": "K-0001", "title": "A: tricky title, with comma", "n": 3,
                "flag": True, "empty": "", "tags": ["a", "b"],
                "urls": ["https://x.org/a#b", "https://y.org/c?d=e"],
                "none": [], "quoted": '"quote" inside', "numstr": "0.1"}
        text = aiw.dump_front_matter(meta, "\nBody\n")
        back, body = aiw.parse_front_matter(text)
        self.assertEqual(back, meta)
        self.assertEqual(body.strip(), "Body")

    def test_rejects_nesting_and_missing_close(self):
        with self.assertRaises(aiw.FormatError):
            aiw.parse_front_matter("---\na: 1\n  b: 2\n---\n")
        with self.assertRaises(aiw.FormatError):
            aiw.parse_front_matter("---\na: 1\n")
        with self.assertRaises(aiw.FormatError):
            aiw.parse_front_matter("no header\n")


class RealRepositoryTests(unittest.TestCase):
    def test_project_files_validate(self):
        errors, _ = aiw.validate(aiw.Repo(ROOT))
        self.assertEqual(errors, [], "\n".join(errors))

    def test_every_task_and_knowledge_file_parses(self):
        repo = aiw.Repo(ROOT)
        self.assertGreaterEqual(len(repo.tasks()), 7)
        self.assertGreaterEqual(len(repo.knowledge()), 15)
        self.assertEqual(repo.errors, [])


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.root = copy_project()
        self.repo = aiw.Repo(self.root)

    def tearDown(self):
        shutil.rmtree(self.root.parent, ignore_errors=True)

    def test_new_task_and_knowledge_get_next_ids_and_validate(self):
        p = aiw.new_task(self.repo, "Check something", "research", "L1", "M1", ["hardware"])
        self.assertTrue(p.name.startswith("T-0008-check-something"))
        k = aiw.new_knowledge(self.repo, "Some claim", "fact", ["hardware"], "owner", [])
        self.assertTrue(k.name.startswith("K-0016-"))
        errors, _ = aiw.validate(self.repo)
        self.assertEqual(errors, [], "\n".join(errors))

    def test_pack_has_every_part_and_labels_unverified(self):
        text = aiw.build_pack(self.repo, "T-0002")
        for needle in ("Project core", "Trust ladder", "Research worker",
                       "WF-0001", "WF-0002", "K-0006", "K-0010",
                       "UNVERIFIED notes", "K-0007", "id: T-0002",
                       "Required reply format", "ESCALATE:"):
            self.assertIn(needle, text)
        trusted, unverified = text.split("# UNVERIFIED notes", 1)
        self.assertIn("K-0006", trusted)          # verified -> trusted block
        self.assertNotIn("**K-0007**", trusted)   # hypothesis -> not trusted
        self.assertIn("**K-0007**", unverified)

    def test_pack_includes_attachments_and_only_relevant_knowledge(self):
        text = aiw.build_pack(self.repo, "T-0007")
        self.assertIn("# Attached file: business/EXP-001-used-car-research-report.md", text)
        self.assertIn("Report template", text)
        self.assertNotIn("**K-0002**", text)  # hardware fact, not relevant to this task
        self.assertIn("**K-0006**", text)     # automotive fact

    def test_validator_rejects_missing_or_outside_attachment(self):
        set_meta(task_path(self.root, "T-0007"), attach=["nope.md", "../../etc/passwd"])
        errors, _ = aiw.validate(self.repo)
        self.assertEqual(sum("attach" in e for e in errors), 2, errors)

    def test_pack_respects_size_limit(self):
        small = aiw.build_pack(self.repo, "T-0002", max_chars=12000)
        big = aiw.build_pack(self.repo, "T-0002", max_chars=60000)
        self.assertLess(len(small), len(big))
        self.assertIn("omitted to fit", small)

    def test_ingest_stores_reply_and_captures_observations_only(self):
        res = aiw.ingest(self.repo, "T-0002", REPLY, "test-model")
        self.assertTrue(res["run"].exists())
        self.assertEqual(len(res["knowledge"]), 2)  # placeholder LESSON skipped
        for kid in res["knowledge"]:
            k = self.repo.find(self.repo.knowledge(), kid)
            self.assertEqual(k.meta["status"], "observation")
        t = self.repo.find(self.repo.tasks(), "T-0002")
        self.assertIn("Check the SATA lane sharing", t.body)
        self.assertEqual(t.meta["status"], "review")
        self.assertEqual(res["escalations"], [])
        errors, _ = aiw.validate(self.repo)
        self.assertEqual(errors, [], "\n".join(errors))

    def test_escalation_blocks_task(self):
        set_meta(task_path(self.root, "T-0007"), status="ready")
        aiw.ingest(self.repo, "T-0007", "ESCALATE: needs the owner's choice of models\n")
        t = self.repo.find(self.repo.tasks(), "T-0007")
        self.assertEqual(t.meta["status"], "blocked")
        self.assertIn("ESCALATED", t.body)

    def test_promote_requires_evidence_and_records_history(self):
        k = aiw.new_knowledge(self.repo, "Claim", "fact", ["hardware"], "worker:research", [])
        kid = aiw.parse_front_matter(k.read_text())[0]["id"]
        with self.assertRaises(SystemExit):
            aiw.promote(self.repo, kid, "verified", "owner", "", [], "", "", "", "")
        aiw.promote(self.repo, kid, "verified", "owner", "", ["https://example.org"],
                    "", "", "2027-06-01", "high")
        doc = self.repo.find(self.repo.knowledge(), kid)
        self.assertEqual(doc.meta["status"], "verified")
        self.assertEqual(doc.meta["verified_by"], "owner")
        self.assertIn("observation -> verified by owner", doc.body)
        errors, _ = aiw.validate(self.repo)
        self.assertEqual(errors, [], "\n".join(errors))

    def test_procedure_needs_tests_to_be_proven(self):
        k = aiw.new_knowledge(self.repo, "How to X", "procedure", ["core"], "owner", [])
        kid = aiw.parse_front_matter(k.read_text())[0]["id"]
        set_meta(k, status="hypothesis")
        set_meta(k, status="proven", verified_by="owner", evidence="worked", tests=["T-0001"])
        errors, _ = aiw.validate(self.repo)
        self.assertTrue(any("proven" in e for e in errors), errors)

    def test_validator_catches_bad_task_and_unapproved_l3(self):
        p = self.root / "tasks" / "T-0099-bad.md"
        p.write_text("---\nid: T-0099\ntitle: Bad\nstatus: maybe\nworker: nobody\n---\n",
                     encoding="utf-8")
        set_meta(task_path(self.root, "T-0006"), status="done")  # L3, not approved
        errors, _ = aiw.validate(self.repo)
        joined = "\n".join(errors)
        self.assertIn("status 'maybe'", joined)
        self.assertIn("worker 'nobody'", joined)
        self.assertIn("missing 'permission'", joined)
        self.assertIn("L3 task is done without approved_by: owner", joined)

    def test_rule_files_must_stay_owner_only(self):
        p = self.root / "rules" / "PERMISSIONS.md"
        p.write_text(p.read_text(encoding="utf-8").replace("owner-only", "anyone"),
                     encoding="utf-8")
        errors, _ = aiw.validate(self.repo)
        self.assertTrue(any("owner-only" in e for e in errors), errors)


class RunTests(unittest.TestCase):
    """End-to-end `aiw run` against a local mock OpenAI-compatible server."""

    @classmethod
    def setUpClass(cls):
        received = cls.received = []

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                received.append((self.path, body, self.headers.get("Authorization")))
                out = json.dumps({"choices": [{"message": {"role": "assistant",
                                                           "content": REPLY}}],
                                  "usage": {"prompt_tokens": 1000,
                                            "completion_tokens": 200}}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)

            def log_message(self, *a):
                pass

        cls.server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}/v1"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def setUp(self):
        self.root = copy_project()
        self.received.clear()
        set_meta(task_path(self.root, "T-0007"), status="ready")

    def tearDown(self):
        shutil.rmtree(self.root.parent, ignore_errors=True)

    def run_cli(self, *args) -> int:
        return aiw.main(["--root", str(self.root), *args])

    def test_run_sends_pack_and_records_reply(self):
        rc = self.run_cli("run", "T-0007", "--base-url", self.url, "--model", "mock")
        self.assertEqual(rc, 0)
        path, body, _ = self.received[0]
        self.assertEqual(path, "/v1/chat/completions")
        self.assertEqual(body["model"], "mock")
        self.assertIn("id: T-0007", body["messages"][0]["content"])
        runs = list((self.root / "runs" / "T-0007").glob("*.md"))
        self.assertEqual(len(runs), 1)
        meta, _ = aiw.parse_front_matter(runs[0].read_text())
        self.assertEqual(meta["prompt_tokens"], 1000)
        repo = aiw.Repo(self.root)
        t = repo.find(repo.tasks(), "T-0007")
        self.assertEqual(t.meta["status"], "review")
        self.assertEqual(len(t.meta["knowledge_out"]), 2)
        errors, _ = aiw.validate(repo)
        self.assertEqual(errors, [], "\n".join(errors))

    def test_stop_file_blocks_run(self):
        (self.root / "STOP").write_text("stop\n")
        with self.assertRaises(SystemExit) as cm:
            self.run_cli("run", "T-0007", "--base-url", self.url, "--model", "mock")
        self.assertIn("STOP", str(cm.exception))
        self.assertEqual(self.received, [])

    def test_permission_above_worker_is_refused(self):
        set_meta(task_path(self.root, "T-0007"), permission="L2")
        with self.assertRaises(SystemExit) as cm:
            self.run_cli("run", "T-0007", "--dry-run")
        self.assertIn("limited to L1", str(cm.exception))

    def test_l3_needs_owner_approval(self):
        w = self.root / "workers" / "research.md"
        set_meta(w, max_permission="L3")
        set_meta(task_path(self.root, "T-0007"), permission="L3")
        with self.assertRaises(SystemExit) as cm:
            self.run_cli("run", "T-0007", "--dry-run")
        self.assertIn("approved_by: owner", str(cm.exception))
        set_meta(task_path(self.root, "T-0007"), approved_by="owner")
        self.assertEqual(self.run_cli("run", "T-0007", "--dry-run"), 0)

    def test_non_worker_tasks_cannot_be_run(self):
        with self.assertRaises(SystemExit):
            self.run_cli("run", "T-0003", "--dry-run")  # assigned to the owner


if __name__ == "__main__":
    unittest.main()
