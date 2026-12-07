#!/usr/bin/env python3
"""aiw - AI Workforce command-line tool (V0.1).

Standard library only, so it runs unchanged on Linux, Windows and macOS,
in a cloud session or on the owner's PC, with no installs.

The repository (plain Markdown files with a small YAML front-matter block)
is the system of record. This tool only reads and writes those files, and
optionally sends a "context pack" to any OpenAI-compatible chat endpoint
(llama.cpp server, Ollama, OpenAI, Groq, OpenRouter, Mistral, ...).

Commands:
  status [--write]                 progress board (writes STATUS.md with --write)
  validate                         check every file against the formats
  new task "Title" [opts]          create a task from the template
  new knowledge "Title" [opts]     create a knowledge entry (status: observation)
  pack TASK_ID [--out FILE]        build the prompt for any model (copy/paste or API)
  ingest TASK_ID REPLY_FILE        record a model reply; capture lessons as observations
  run TASK_ID                      pack -> model endpoint -> ingest (needs AIW_BASE_URL)
  promote K_ID STATUS --by WHO     move a knowledge entry up/down the trust ladder

Run `python aiw.py <command> -h` for options.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

VERSION = "0.1.0"

# --------------------------------------------------------------------------
# Vocabulary (keep in sync with memory/FORMAT.md, tasks/FORMAT.md,
# rules/PERMISSIONS.md)
# --------------------------------------------------------------------------
TASK_STATUSES = ["inbox", "ready", "active", "blocked", "review", "done", "dropped"]
PERMISSION_LEVELS = ["L0", "L1", "L2", "L3"]
KNOWLEDGE_KINDS = ["fact", "lesson", "procedure"]
FACT_STATUSES = ["observation", "hypothesis", "verified", "refuted", "superseded"]
PROCEDURE_STATUSES = ["hypothesis", "tested", "proven", "refuted", "superseded"]
TRUSTED_STATUSES = {"verified", "tested", "proven"}
UNTRUSTED_ACTIVE = {"observation", "hypothesis"}
CONFIDENCE = ["low", "medium", "high"]

TASK_REQUIRED = ["id", "title", "status", "worker", "permission", "created", "updated"]
KNOWLEDGE_REQUIRED = ["id", "title", "kind", "status", "domain", "created", "updated",
                      "created_by"]
WORKER_REQUIRED = ["id", "name", "version", "max_permission", "workflows", "domains"]
WORKFLOW_REQUIRED = ["id", "title", "version", "status"]
WORKFLOW_STATUSES = ["draft", "tested", "proven", "retired"]

ID_RE = {
    "task": re.compile(r"^T-\d{4}$"),
    "knowledge": re.compile(r"^K-\d{4}$"),
    "workflow": re.compile(r"^WF-\d{4}$"),
}

# Tasks may also be assigned to the human owner or to the Big Brain role,
# which are not worker files. `aiw run` only runs tasks assigned to a worker.
NON_WORKER_ASSIGNEES = {"owner", "big-brain"}

STOP_FILE = "STOP"
PACK_BEGIN = "<!-- pack:begin -->"
PACK_END = "<!-- pack:end -->"


def today() -> str:
    return _dt.date.today().isoformat()


def now_stamp() -> str:
    return _dt.datetime.now().strftime("%Y-%m-%dT%H-%M-%S")


# --------------------------------------------------------------------------
# Front matter: a strict subset of YAML that any YAML parser can also read.
#   key: value            (string, int, true/false; quotes optional)
#   key: [a, b, "c, d"]   (inline list)
#   key:                  (block list on following lines)
#     - item
# No nesting, no inline comments (URLs contain '#').
# --------------------------------------------------------------------------
class FormatError(Exception):
    pass


def _parse_scalar(raw: str):
    s = raw.strip()
    if s == "":
        return ""
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        inner = s[1:-1]
        if s[0] == '"':
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
        return inner
    if s in ("true", "false"):
        return s == "true"
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    return s


def _split_inline_list(body: str) -> list:
    items, buf, quote = [], "", None
    for ch in body:
        if quote:
            buf += ch
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
            buf += ch
        elif ch == ",":
            items.append(buf)
            buf = ""
        else:
            buf += ch
    if buf.strip():
        items.append(buf)
    return [_parse_scalar(i) for i in items if i.strip() != ""]


def parse_front_matter(text: str):
    """Return (meta: dict, body: str). Raises FormatError on malformed input."""
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        raise FormatError("file must start with a '---' front-matter line")
    lines = text.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        raise FormatError("front matter is not closed with '---'")
    meta: dict = {}
    current_list_key = None
    for n, line in enumerate(lines[1:end], start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        stripped = line.strip()
        if stripped.startswith("- ") or stripped == "-":
            if current_list_key is None:
                raise FormatError(f"line {n}: list item without a key")
            meta[current_list_key].append(_parse_scalar(stripped[1:]))
            continue
        if ":" not in line:
            raise FormatError(f"line {n}: expected 'key: value'")
        key, _, value = line.partition(":")
        key = key.strip()
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
            raise FormatError(f"line {n}: invalid key '{key}'")
        if line[0].isspace():
            raise FormatError(f"line {n}: nested keys are not supported")
        value = value.strip()
        if value == "":
            meta[key] = []
            current_list_key = key
        elif value.startswith("[") and value.endswith("]"):
            meta[key] = _split_inline_list(value[1:-1])
            current_list_key = None
        else:
            meta[key] = _parse_scalar(value)
            current_list_key = None
    # an empty block list that never got items means "empty string" unless
    # the template intends a list; callers normalise with as_list()
    body = "\n".join(lines[end + 1:])
    if text.endswith("\n"):
        body += "\n"
    return meta, body


def _needs_quotes(s: str) -> bool:
    if s == "":
        return True
    if s in ("true", "false") or re.fullmatch(r"-?\d+", s):
        return True
    if s[0] in "[{\"'-#&*!|>%@`" or s.endswith(":") or ": " in s or " #" in s:
        return True
    return False


def _fmt_scalar(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    s = str(v)
    if _needs_quotes(s):
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return s


def dump_front_matter(meta: dict, body: str) -> str:
    out = ["---"]
    for key, value in meta.items():
        if isinstance(value, list):
            simple = all(isinstance(i, (str, int)) and "," not in str(i)
                         and '"' not in str(i) and ": " not in str(i)
                         and str(i).strip() == str(i) and str(i) != ""
                         for i in value)
            inline = ", ".join(_fmt_scalar(i) for i in value)
            if not value:
                out.append(f"{key}: []")
            elif simple and len(inline) <= 60:
                out.append(f"{key}: [{inline}]")
            else:
                out.append(f"{key}:")
                out.extend(f"  - {_fmt_scalar(i)}" for i in value)
        else:
            out.append(f"{key}: {_fmt_scalar(value)}")
    out.append("---")
    text = "\n".join(out) + "\n"
    if body and not body.startswith("\n"):
        text += "\n"
    return text + body


def as_list(v) -> list:
    if v is None or v == "":
        return []
    if isinstance(v, list):
        return v
    return [v]


# --------------------------------------------------------------------------
# Repository model
# --------------------------------------------------------------------------
class Doc:
    def __init__(self, path: Path, meta: dict, body: str):
        self.path, self.meta, self.body = path, meta, body

    @property
    def id(self) -> str:
        return str(self.meta.get("id", ""))

    def save(self) -> None:
        self.path.write_text(dump_front_matter(self.meta, self.body), encoding="utf-8")


def slugify(title: str, limit: int = 48) -> str:
    s = title.lower()
    for a, b in (("æ", "ae"), ("ø", "o"), ("å", "a"), ("ä", "a"), ("ö", "o"), ("ü", "u")):
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return (s[:limit].rstrip("-")) or "untitled"


class Repo:
    def __init__(self, root: Path):
        self.root = root
        self.errors: list = []

    # -- locations ---------------------------------------------------------
    @property
    def tasks_dir(self) -> Path:
        return self.root / "tasks"

    @property
    def knowledge_dir(self) -> Path:
        return self.root / "memory" / "knowledge"

    @property
    def workers_dir(self) -> Path:
        return self.root / "workers"

    @property
    def workflows_dir(self) -> Path:
        return self.root / "workflows"

    @property
    def runs_dir(self) -> Path:
        return self.root / "runs"

    @property
    def templates_dir(self) -> Path:
        return self.root / "templates"

    # -- loading -----------------------------------------------------------
    def _load_dir(self, d: Path, pattern: str, skip=("readme.md",)) -> list:
        docs = []
        if not d.exists():
            return docs
        for p in sorted(d.glob(pattern)):
            if p.name.lower() in skip:
                continue
            try:
                meta, body = parse_front_matter(p.read_text(encoding="utf-8"))
                docs.append(Doc(p, meta, body))
            except FormatError as e:
                self.errors.append(f"{self.rel(p)}: {e}")
        return docs

    def rel(self, p: Path) -> str:
        try:
            return str(p.relative_to(self.root)).replace("\\", "/")
        except ValueError:
            return str(p)

    def tasks(self) -> list:
        return self._load_dir(self.tasks_dir, "T-*.md")

    def knowledge(self) -> list:
        return self._load_dir(self.knowledge_dir, "K-*.md")

    def workers(self) -> list:
        return self._load_dir(self.workers_dir, "*.md")

    def workflows(self) -> list:
        return self._load_dir(self.workflows_dir, "WF-*.md")

    def find(self, docs: list, doc_id: str) -> Doc:
        for d in docs:
            if d.id == doc_id:
                return d
        raise SystemExit(f"error: {doc_id} not found")

    def next_id(self, prefix: str, docs: list) -> str:
        nums = [int(d.id.split("-")[1]) for d in docs
                if d.id.startswith(prefix + "-") and d.id.split("-")[1].isdigit()]
        return f"{prefix}-{(max(nums) + 1 if nums else 1):04d}"

    def stopped(self) -> bool:
        return (self.root / STOP_FILE).exists()


def find_root(start: Path | None = None) -> Path:
    env = os.environ.get("AIW_ROOT")
    if env:
        return Path(env).resolve()
    candidates = []
    if start:
        candidates.append(start.resolve())
    candidates.append(Path.cwd().resolve())
    candidates.append(Path(__file__).resolve().parent)
    for c in candidates:
        for p in [c, *c.parents]:
            if (p / "BOOTSTRAP.md").exists() and (p / "tasks").is_dir():
                return p
    raise SystemExit("error: could not find the ai-workforce folder (BOOTSTRAP.md). "
                     "Run from inside it or set AIW_ROOT.")


# --------------------------------------------------------------------------
# validate
# --------------------------------------------------------------------------
def _date_ok(v) -> bool:
    try:
        _dt.date.fromisoformat(str(v))
        return True
    except ValueError:
        return False


def validate(repo: Repo) -> tuple:
    """Return (errors, warnings)."""
    repo.errors = []
    tasks, know = repo.tasks(), repo.knowledge()
    workers, flows = repo.workers(), repo.workflows()
    errors, warnings = list(repo.errors), []
    worker_ids = {w.id for w in workers}
    flow_ids = {f.id for f in flows}
    know_ids = {k.id for k in know}

    def dupes(docs, label):
        seen = {}
        for d in docs:
            if d.id in seen:
                errors.append(f"duplicate {label} id {d.id}: {repo.rel(d.path)} "
                              f"and {repo.rel(seen[d.id])}")
            seen[d.id] = d.path

    for group, label in ((tasks, "task"), (know, "knowledge"), (workers, "worker"),
                         (flows, "workflow")):
        dupes(group, label)

    for t in tasks:
        where, m = repo.rel(t.path), t.meta
        for k in TASK_REQUIRED:
            if m.get(k) in (None, "", []):
                errors.append(f"{where}: missing '{k}'")
        if t.id and not ID_RE["task"].match(t.id):
            errors.append(f"{where}: id must look like T-0001")
        if t.id and not t.path.name.startswith(t.id):
            errors.append(f"{where}: file name must start with its id {t.id}")
        if m.get("status") and m["status"] not in TASK_STATUSES:
            errors.append(f"{where}: status '{m['status']}' not in {TASK_STATUSES}")
        if m.get("permission") and m["permission"] not in PERMISSION_LEVELS:
            errors.append(f"{where}: permission '{m['permission']}' not in {PERMISSION_LEVELS}")
        if m.get("worker") and m["worker"] not in worker_ids \
                and m["worker"] not in NON_WORKER_ASSIGNEES:
            errors.append(f"{where}: worker '{m['worker']}' has no definition in workers/ "
                          f"(or use one of {sorted(NON_WORKER_ASSIGNEES)})")
        if m.get("permission") == "L3" and m.get("status") in ("active", "done") \
                and m.get("approved_by") != "owner":
            errors.append(f"{where}: L3 task is {m['status']} without approved_by: owner")
        for k in ("created", "updated"):
            if m.get(k) and not _date_ok(m[k]):
                errors.append(f"{where}: '{k}' must be YYYY-MM-DD")
        for rel in as_list(m.get("attach")):
            ap = (repo.root / str(rel)).resolve()
            if repo.root.resolve() not in ap.parents or not ap.is_file():
                errors.append(f"{where}: attach '{rel}' is not a file inside the project")
        for ref in as_list(m.get("knowledge_out")):
            if ref not in know_ids:
                errors.append(f"{where}: knowledge_out references unknown {ref}")
        for k in ("time_spent_min", "cost_nok", "revenue_nok"):
            if k in m and m[k] != "" and not isinstance(m[k], int):
                errors.append(f"{where}: '{k}' must be a whole number")
        if m.get("status") == "done" and "## Result" in t.body:
            section = t.body.split("## Result", 1)[1].split("\n## ", 1)[0]
            if not section.strip() or section.strip().startswith("_("):
                warnings.append(f"{where}: done but the Result section is empty")

    for k in know:
        where, m = repo.rel(k.path), k.meta
        for key in KNOWLEDGE_REQUIRED:
            if m.get(key) in (None, "", []):
                errors.append(f"{where}: missing '{key}'")
        if k.id and not ID_RE["knowledge"].match(k.id):
            errors.append(f"{where}: id must look like K-0001")
        if k.id and not k.path.name.startswith(k.id):
            errors.append(f"{where}: file name must start with its id {k.id}")
        kind, status = m.get("kind"), m.get("status")
        if kind and kind not in KNOWLEDGE_KINDS:
            errors.append(f"{where}: kind '{kind}' not in {KNOWLEDGE_KINDS}")
        allowed = PROCEDURE_STATUSES if kind == "procedure" else FACT_STATUSES
        if status and status not in allowed:
            errors.append(f"{where}: status '{status}' not allowed for kind '{kind}' "
                          f"(allowed: {allowed})")
        if m.get("confidence") and m["confidence"] not in CONFIDENCE:
            errors.append(f"{where}: confidence must be one of {CONFIDENCE}")
        if status in TRUSTED_STATUSES:
            if not m.get("verified_by"):
                errors.append(f"{where}: status '{status}' requires 'verified_by'")
            if not as_list(m.get("sources")) and not str(m.get("evidence", "")).strip():
                errors.append(f"{where}: status '{status}' requires 'sources' or 'evidence'")
            if m.get("verified_by") and m.get("verified_by") == m.get("created_by") \
                    and m.get("verified_by") != "owner":
                warnings.append(f"{where}: verified by the same worker that created it "
                                f"(prefer an independent check)")
        if status == "tested" and len(as_list(m.get("tests"))) < 1:
            errors.append(f"{where}: 'tested' requires at least 1 entry in 'tests'")
        if status == "proven" and len(as_list(m.get("tests"))) < 3:
            errors.append(f"{where}: 'proven' requires at least 3 entries in 'tests'")
        if status == "superseded" and not m.get("superseded_by"):
            errors.append(f"{where}: 'superseded' requires 'superseded_by'")
        if m.get("review_by"):
            if not _date_ok(m["review_by"]):
                errors.append(f"{where}: 'review_by' must be YYYY-MM-DD")
            elif str(m["review_by"]) < today() and status in TRUSTED_STATUSES:
                warnings.append(f"{where}: review_by {m['review_by']} has passed - re-verify")
        elif status in TRUSTED_STATUSES and kind == "fact":
            warnings.append(f"{where}: trusted fact without 'review_by' (facts go stale)")

    for w in workers:
        where, m = repo.rel(w.path), w.meta
        for key in WORKER_REQUIRED:
            if m.get(key) in (None, "", []):
                errors.append(f"{where}: missing '{key}'")
        if m.get("max_permission") and m["max_permission"] not in PERMISSION_LEVELS:
            errors.append(f"{where}: max_permission not in {PERMISSION_LEVELS}")
        for f in as_list(m.get("workflows")):
            if f not in flow_ids:
                errors.append(f"{where}: references unknown workflow {f}")

    for f in flows:
        where, m = repo.rel(f.path), f.meta
        for key in WORKFLOW_REQUIRED:
            if m.get(key) in (None, "", []):
                errors.append(f"{where}: missing '{key}'")
        if f.id and not ID_RE["workflow"].match(f.id):
            errors.append(f"{where}: id must look like WF-0001")
        if m.get("status") and m["status"] not in WORKFLOW_STATUSES:
            errors.append(f"{where}: status not in {WORKFLOW_STATUSES}")

    # The rules folder is owner-only. Workers may not mark rule files as
    # changed by themselves; enforced by review, flagged here if a rule file
    # lacks its owner header.
    rules_dir = repo.root / "rules"
    for p in sorted(rules_dir.glob("*.md")) if rules_dir.exists() else []:
        head = p.read_text(encoding="utf-8")[:400]
        if "owner-only" not in head:
            errors.append(f"{repo.rel(p)}: rule files must declare 'owner-only' near the top")

    return errors, warnings


# --------------------------------------------------------------------------
# status board
# --------------------------------------------------------------------------
def status_board(repo: Repo) -> str:
    tasks, know = repo.tasks(), repo.knowledge()
    lines = [f"# Status board", "",
             f"_Generated by `aiw status --write` on {today()}. Do not edit by hand._", ""]
    if repo.stopped():
        lines += ["> **EMERGENCY STOP IS ON** (`STOP` file present). "
                  "`aiw run` refuses to call any model until it is deleted.", ""]
    lines += ["## Tasks", "", "| Status | Count |", "|---|---|"]
    for s in TASK_STATUSES:
        n = sum(1 for t in tasks if t.meta.get("status") == s)
        if n:
            lines.append(f"| {s} | {n} |")
    lines += ["", "| ID | Title | Status | Worker | Perm |", "|---|---|---|---|---|"]
    order = {s: i for i, s in enumerate(TASK_STATUSES)}
    for t in sorted(tasks, key=lambda d: (order.get(d.meta.get("status"), 99), d.id)):
        if t.meta.get("status") in ("done", "dropped"):
            continue
        m = t.meta
        lines.append(f"| {t.id} | {m.get('title','')} | {m.get('status','')} | "
                     f"{m.get('worker','')} | {m.get('permission','')} |")
    done = [t for t in tasks if t.meta.get("status") == "done"]
    if done:
        lines += ["", "Done: " + ", ".join(f"{t.id} {t.meta.get('title','')}" for t in done)]

    lines += ["", "## Knowledge (by trust level)", "", "| Kind | Status | Count |",
              "|---|---|---|"]
    combos: dict = {}
    for k in know:
        key = (k.meta.get("kind", "?"), k.meta.get("status", "?"))
        combos[key] = combos.get(key, 0) + 1
    for (kind, st), n in sorted(combos.items()):
        lines.append(f"| {kind} | {st} | {n} |")

    def total(field):
        return sum(int(t.meta.get(field, 0) or 0) for t in tasks
                   if isinstance(t.meta.get(field, 0), int))
    lines += ["", "## Measured totals (from task files)", "",
              f"- Time logged: {total('time_spent_min')} min",
              f"- Costs: {total('cost_nok')} NOK",
              f"- Revenue: {total('revenue_nok')} NOK (milestone M4 = first 100 NOK)", ""]
    return "\n".join(lines)


# --------------------------------------------------------------------------
# new
# --------------------------------------------------------------------------
def _template(repo: Repo, name: str) -> tuple:
    p = repo.templates_dir / name
    return parse_front_matter(p.read_text(encoding="utf-8"))


def new_task(repo: Repo, title: str, worker: str, permission: str,
             milestone: str, domains: list) -> Path:
    if permission not in PERMISSION_LEVELS:
        raise SystemExit(f"error: permission must be one of {PERMISSION_LEVELS}")
    meta, body = _template(repo, "task.md")
    tid = repo.next_id("T", repo.tasks())
    meta.update({"id": tid, "title": title, "status": "inbox", "worker": worker,
                 "permission": permission, "created": today(), "updated": today(),
                 "milestone": milestone, "domains": domains})
    path = repo.tasks_dir / f"{tid}-{slugify(title)}.md"
    Doc(path, meta, body).save()
    return path


def new_knowledge(repo: Repo, title: str, kind: str, domains: list, by: str,
                  sources: list, status: str = "observation", body_text: str = "") -> Path:
    if kind not in KNOWLEDGE_KINDS:
        raise SystemExit(f"error: kind must be one of {KNOWLEDGE_KINDS}")
    meta, body = _template(repo, "knowledge.md")
    kid = repo.next_id("K", repo.knowledge())
    meta.update({"id": kid, "title": title, "kind": kind, "status": status,
                 "domain": domains or ["core"], "created": today(), "updated": today(),
                 "created_by": by, "sources": sources})
    if body_text:
        body = body.replace("_(the claim or lesson, in one or two sentences)_", body_text, 1)
    path = repo.knowledge_dir / f"{kid}-{slugify(title)}.md"
    Doc(path, meta, body).save()
    return path


# --------------------------------------------------------------------------
# pack: one self-contained prompt that any model can work from
# --------------------------------------------------------------------------
OUTPUT_CONTRACT = """\
## Required reply format

Reply in Markdown with exactly these sections. The owner's tooling parses the
tagged lines, so keep each tagged item on ONE line.

### Result
The deliverable itself.

### Verification
One line per important claim: `- claim - VERIFIED|LIKELY|UNVERIFIED|CONFLICTING - source`.
VERIFIED needs a primary source or two independent reputable sources.

### Lessons
Tagged lines (zero or more). These are stored as *observations*, never as trusted
knowledge, until checked:
FACT: <a reusable factual claim> | source: <url or reference>
LESSON: <what would make this kind of task faster or better next time> | evidence: <what happened>

### Next
NEXT: <suggested follow-up task, one line each> (zero or more)

### Escalation
ESCALATE: <reason> - only if the task exceeds your permission level, needs the
owner's decision, or you could not do it reliably. Otherwise write "none".
"""


def _section(text: str, begin: str, end: str) -> str:
    if begin in text and end in text:
        return text.split(begin, 1)[1].split(end, 1)[0].strip()
    return text.strip()


def _domains_of(doc: Doc) -> set:
    return {str(x) for x in as_list(doc.meta.get("domain") or doc.meta.get("domains"))}


def build_pack(repo: Repo, task_id: str, max_chars: int = 24000) -> str:
    tasks = repo.tasks()
    task = repo.find(tasks, task_id)
    workers = repo.workers()
    worker_id = task.meta.get("worker")
    worker = next((w for w in workers if w.id == worker_id), None)
    flows = repo.workflows()

    boot = (repo.root / "BOOTSTRAP.md").read_text(encoding="utf-8")
    core = _section(boot, PACK_BEGIN, PACK_END)

    parts = [f"# Context pack for {task.id} (aiw {VERSION}, built {today()})", "",
             "You are acting as a worker in the owner's AI Workforce project. Everything you",
             "need is in this pack. Do not assume facts that are not here or that you cannot",
             "verify.", "", "---", "", core, ""]
    if worker:
        parts += ["---", "", f"# Your role: {worker.meta.get('name')} "
                  f"(v{worker.meta.get('version')})", "", worker.body.strip(), ""]
        for fid in as_list(worker.meta.get("workflows")):
            f = next((x for x in flows if x.id == fid), None)
            if f:
                parts += ["---", "", f"# Workflow {f.id}: {f.meta.get('title')} "
                          f"(v{f.meta.get('version')}, {f.meta.get('status')})", "",
                          f.body.strip(), ""]

    # Reference files the task attaches (e.g. a report template). Essential
    # context, so they go in before knowledge.
    for rel in as_list(task.meta.get("attach")):
        p = (repo.root / str(rel)).resolve()
        if repo.root.resolve() in p.parents and p.is_file():
            parts += ["---", "", f"# Attached file: {rel}", "",
                      p.read_text(encoding="utf-8").strip(), ""]
        else:
            parts += ["---", "", f"# Attached file: {rel} (NOT FOUND - tell the owner)", ""]

    # Knowledge: selected by the task's own domains (plus 'core'), so small
    # models get only what is relevant. Falls back to the worker's domains when
    # the task names none. Trusted first, then a clearly labelled unverified block.
    task_domains = {str(d) for d in as_list(task.meta.get("domains"))}
    if not task_domains and worker:
        task_domains = {str(d) for d in as_list(worker.meta.get("domains"))}
    wanted = task_domains | {"core"}
    know = [k for k in repo.knowledge() if _domains_of(k) & wanted]
    trusted = [k for k in know if k.meta.get("status") in TRUSTED_STATUSES]
    unverified = [k for k in know if k.meta.get("status") in UNTRUSTED_ACTIVE]

    task_text = dump_front_matter(task.meta, task.body)
    tail = ["---", "", "# The task", "", task_text.strip(), "", "---", "", OUTPUT_CONTRACT]
    budget = max_chars - len("\n".join(parts)) - len("\n".join(tail)) - 200

    def fmt(k: Doc) -> str:
        src = as_list(k.meta.get("sources"))
        src_txt = f" Sources: {', '.join(map(str, src))}." if src else ""
        claim = k.body.strip().split("\n\n")[0].strip()
        return (f"- **{k.id}** [{k.meta.get('kind')}, {k.meta.get('status')}, "
                f"confidence {k.meta.get('confidence', '?')}] {k.meta.get('title')}: "
                f"{claim}{src_txt}")

    kparts = ["---", "", "# Trusted knowledge (verified / tested / proven)", ""]
    used = 0
    skipped = 0
    for k in trusted:
        line = fmt(k)
        if used + len(line) > budget * 0.75:
            skipped += 1
            continue
        kparts.append(line)
        used += len(line)
    if not trusted:
        kparts.append("- (none yet for these domains)")
    kparts += ["", "# UNVERIFIED notes (observations / hypotheses) - do NOT treat as fact", ""]
    for k in unverified:
        line = fmt(k)
        if used + len(line) > budget:
            skipped += 1
            continue
        kparts.append(line)
        used += len(line)
    if not unverified:
        kparts.append("- (none)")
    if skipped:
        kparts += ["", f"_({skipped} knowledge entries omitted to fit the size limit.)_"]
    kparts.append("")
    return "\n".join(parts + kparts + tail)


# --------------------------------------------------------------------------
# ingest: record a reply and capture lessons (as observations only)
# --------------------------------------------------------------------------
TAG_RE = re.compile(r"^\s*[-*]?\s*(FACT|LESSON|NEXT|ESCALATE)\s*:\s*(.+?)\s*$", re.M)


def parse_tags(reply: str) -> dict:
    tags = {"FACT": [], "LESSON": [], "NEXT": [], "ESCALATE": []}
    for tag, value in TAG_RE.findall(reply):
        value = value.strip().strip("`")
        if tag == "ESCALATE" and value.lower().rstrip(".") in ("none", "n/a", "no"):
            continue
        if value.startswith("<") and value.endswith(">"):
            continue  # untouched template placeholder
        tags[tag].append(value)
    return tags


def _append_to_section(body: str, heading: str, text: str) -> str:
    marker = f"## {heading}"
    if marker not in body:
        return body.rstrip() + f"\n\n{marker}\n\n{text}\n"
    head, rest = body.split(marker, 1)
    nxt = rest.find("\n## ")
    section = rest if nxt == -1 else rest[:nxt]
    after = "" if nxt == -1 else rest[nxt:]
    section = re.sub(r"\n_\([^)]*\)_\n?", "\n", section)  # drop placeholder
    return head + marker + section.rstrip() + "\n" + text + "\n" + after


def ingest(repo: Repo, task_id: str, reply: str, model: str = "unknown",
           meta_extra: dict | None = None) -> dict:
    task = repo.find(repo.tasks(), task_id)
    run_dir = repo.runs_dir / task.id
    run_dir.mkdir(parents=True, exist_ok=True)
    stamp = now_stamp()
    run_path = run_dir / f"{stamp}.md"
    run_meta = {"task": task.id, "model": model, "date": today()}
    run_meta.update(meta_extra or {})
    Doc(run_path, run_meta, "\n" + reply.strip() + "\n").save()

    tags = parse_tags(reply)
    created = []
    by = f"worker:{task.meta.get('worker')}"
    domains = [str(d) for d in as_list(task.meta.get("domains"))] or ["core"]
    for fact in tags["FACT"]:
        claim, _, src = fact.partition("| source:")
        p = new_knowledge(repo, claim.strip()[:90], "fact", domains, by,
                          [src.strip()] if src.strip() else [], body_text=claim.strip()
                          + f"\n\nCaptured from {repo.rel(run_path)}.")
        created.append(p)
    for lesson in tags["LESSON"]:
        claim, _, ev = lesson.partition("| evidence:")
        p = new_knowledge(repo, claim.strip()[:90], "lesson", domains, by, [],
                          body_text=claim.strip() + (f"\n\nEvidence: {ev.strip()}" if ev else "")
                          + f"\n\nCaptured from {repo.rel(run_path)}.")
        created.append(p)

    new_ids = []
    for p in created:
        m, _ = parse_front_matter(p.read_text(encoding="utf-8"))
        new_ids.append(m["id"])

    task = repo.find(repo.tasks(), task_id)  # reload
    log = f"- {today()} run by `{model}` -> `{repo.rel(run_path)}`"
    if new_ids:
        log += f"; captured observations {', '.join(new_ids)}"
    body = _append_to_section(task.body, "Log", log)
    if tags["NEXT"]:
        body = _append_to_section(body, "Suggested next",
                                  "\n".join(f"- {n}" for n in tags["NEXT"]))
    m = task.meta
    m["knowledge_out"] = list(dict.fromkeys(as_list(m.get("knowledge_out")) + new_ids))
    if tags["ESCALATE"]:
        m["status"] = "blocked"
        body = _append_to_section(body, "Log", "".join(
            f"- {today()} ESCALATED: {e}\n" for e in tags["ESCALATE"]).rstrip())
    elif m.get("status") in ("ready", "active", "inbox"):
        m["status"] = "review"
    m["updated"] = today()
    task.body = body
    task.save()
    return {"run": run_path, "knowledge": new_ids, "escalations": tags["ESCALATE"],
            "next": tags["NEXT"]}


# --------------------------------------------------------------------------
# run: send the pack to an OpenAI-compatible endpoint
# --------------------------------------------------------------------------
def check_run_allowed(repo: Repo, task: Doc) -> None:
    if repo.stopped():
        raise SystemExit("refused: emergency STOP file is present. Delete it to resume.")
    workers = repo.workers()
    worker = next((w for w in workers if w.id == task.meta.get("worker")), None)
    if worker is None:
        raise SystemExit(f"refused: task worker '{task.meta.get('worker')}' is not defined")
    lvl = PERMISSION_LEVELS.index
    if lvl(task.meta.get("permission", "L3")) > lvl(worker.meta.get("max_permission", "L0")):
        raise SystemExit(f"refused: task needs {task.meta.get('permission')} but worker "
                         f"'{worker.id}' is limited to {worker.meta.get('max_permission')}")
    if task.meta.get("permission") == "L3" and task.meta.get("approved_by") != "owner":
        raise SystemExit("refused: L3 task needs 'approved_by: owner' in the task file")
    if task.meta.get("status") in ("done", "dropped", "blocked"):
        raise SystemExit(f"refused: task status is '{task.meta.get('status')}'")


def call_model(base_url: str, model: str, prompt: str, api_key: str = "",
               timeout: int = 600) -> tuple:
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {"model": model, "messages": [{"role": "user", "content": prompt}],
               "temperature": 0.2}
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    if api_key:
        req.add_header("Authorization", f"Bearer {api_key}")
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise SystemExit(f"model endpoint returned HTTP {e.code}: "
                         f"{e.read().decode('utf-8', 'replace')[:500]}")
    except urllib.error.URLError as e:
        raise SystemExit(f"could not reach model endpoint {url}: {e.reason}")
    seconds = round(time.time() - t0, 1)
    try:
        text = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise SystemExit(f"unexpected response shape: {json.dumps(data)[:500]}")
    usage = data.get("usage") or {}
    return text, {"seconds": seconds,
                  "prompt_tokens": usage.get("prompt_tokens", ""),
                  "completion_tokens": usage.get("completion_tokens", "")}


# --------------------------------------------------------------------------
# promote: move along the trust ladder with evidence
# --------------------------------------------------------------------------
def promote(repo: Repo, kid: str, status: str, by: str, evidence: str,
            sources: list, test_ref: str, superseded_by: str, review_by: str,
            confidence: str) -> Doc:
    k = repo.find(repo.knowledge(), kid)
    kind = k.meta.get("kind")
    allowed = PROCEDURE_STATUSES if kind == "procedure" else FACT_STATUSES
    if status not in allowed:
        raise SystemExit(f"error: '{status}' not allowed for kind '{kind}' ({allowed})")
    m = k.meta
    if sources:
        m["sources"] = list(dict.fromkeys(as_list(m.get("sources")) + sources))
    if evidence:
        old = str(m.get("evidence", "")).strip()
        m["evidence"] = (old + " / " if old else "") + evidence
    if test_ref:
        m["tests"] = as_list(m.get("tests")) + [test_ref]
    if status in TRUSTED_STATUSES:
        if not as_list(m.get("sources")) and not str(m.get("evidence", "")).strip():
            raise SystemExit("refused: give --source or --evidence to trust an entry")
        m["verified_by"] = by
    if status == "superseded":
        if not superseded_by:
            raise SystemExit("refused: --superseded-by is required")
        m["superseded_by"] = superseded_by
    if review_by:
        m["review_by"] = review_by
    if confidence:
        m["confidence"] = confidence
    note = f"\n- {today()}: {m.get('status')} -> {status} by {by}" + \
           (f" ({evidence})" if evidence else "")
    m["status"] = status
    m["updated"] = today()
    k.body = _append_to_section(k.body, "History", note.strip())
    k.save()
    return k


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="aiw", description="AI Workforce tool " + VERSION)
    ap.add_argument("--root", help="path to the ai-workforce folder")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("status", help="show the progress board")
    s.add_argument("--write", action="store_true", help="also write STATUS.md")

    sub.add_parser("validate", help="check all files")

    n = sub.add_parser("new", help="create a task or knowledge entry")
    n.add_argument("type", choices=["task", "knowledge"])
    n.add_argument("title")
    n.add_argument("--worker", default="research")
    n.add_argument("--permission", default="L1")
    n.add_argument("--milestone", default="")
    n.add_argument("--domain", default="", help="comma-separated domains")
    n.add_argument("--kind", default="fact")
    n.add_argument("--by", default="owner")
    n.add_argument("--source", action="append", default=[])

    p = sub.add_parser("pack", help="build the prompt for a task")
    p.add_argument("task_id")
    p.add_argument("--out")
    p.add_argument("--max-chars", type=int, default=int(os.environ.get("AIW_MAX_CHARS", 24000)))

    i = sub.add_parser("ingest", help="record a model reply for a task")
    i.add_argument("task_id")
    i.add_argument("reply_file", help="file with the reply, or - for stdin")
    i.add_argument("--model", default="manual")

    r = sub.add_parser("run", help="send a task to an OpenAI-compatible endpoint")
    r.add_argument("task_id")
    r.add_argument("--base-url", default=os.environ.get("AIW_BASE_URL", ""))
    r.add_argument("--model", default=os.environ.get("AIW_MODEL", ""))
    r.add_argument("--max-chars", type=int, default=int(os.environ.get("AIW_MAX_CHARS", 24000)))
    r.add_argument("--dry-run", action="store_true", help="check permissions, build pack, stop")

    pr = sub.add_parser("promote", help="change a knowledge entry's trust status")
    pr.add_argument("kid")
    pr.add_argument("status")
    pr.add_argument("--by", required=True, help="who checked it (owner, big-brain, worker:qa ...)")
    pr.add_argument("--evidence", default="")
    pr.add_argument("--source", action="append", default=[])
    pr.add_argument("--test", default="", help="reference to a test run (task id or run file)")
    pr.add_argument("--superseded-by", default="")
    pr.add_argument("--review-by", default="")
    pr.add_argument("--confidence", default="")

    args = ap.parse_args(argv)
    repo = Repo(find_root(Path(args.root) if args.root else None))

    if args.cmd == "status":
        board = status_board(repo)
        print(board)
        if args.write:
            (repo.root / "STATUS.md").write_text(board, encoding="utf-8")
        return 0

    if args.cmd == "validate":
        errors, warnings = validate(repo)
        for w in warnings:
            print(f"warning: {w}")
        for e in errors:
            print(f"ERROR: {e}")
        print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
        return 1 if errors else 0

    if args.cmd == "new":
        domains = [d.strip() for d in args.domain.split(",") if d.strip()]
        if args.type == "task":
            path = new_task(repo, args.title, args.worker, args.permission,
                            args.milestone, domains)
        else:
            path = new_knowledge(repo, args.title, args.kind, domains, args.by, args.source)
        print(repo.rel(path))
        return 0

    if args.cmd == "pack":
        text = build_pack(repo, args.task_id, args.max_chars)
        if args.out:
            Path(args.out).write_text(text, encoding="utf-8")
            print(f"wrote {args.out} ({len(text)} characters)")
        else:
            print(text)
        return 0

    if args.cmd == "ingest":
        reply = sys.stdin.read() if args.reply_file == "-" else \
            Path(args.reply_file).read_text(encoding="utf-8")
        res = ingest(repo, args.task_id, reply, args.model)
        print(f"recorded {repo.rel(res['run'])}")
        if res["knowledge"]:
            print("new observations (unverified): " + ", ".join(res["knowledge"]))
        if res["escalations"]:
            print("ESCALATED - task set to blocked: " + " | ".join(res["escalations"]))
        return 0

    if args.cmd == "run":
        task = repo.find(repo.tasks(), args.task_id)
        check_run_allowed(repo, task)
        text = build_pack(repo, args.task_id, args.max_chars)
        if args.dry_run:
            print(f"ok: {args.task_id} may run; pack is {len(text)} characters")
            return 0
        if not args.base_url or not args.model:
            raise SystemExit("error: set AIW_BASE_URL and AIW_MODEL (or --base-url/--model). "
                             "Example for a local llama.cpp server: "
                             "AIW_BASE_URL=http://127.0.0.1:8080/v1 AIW_MODEL=local")
        reply, info = call_model(args.base_url, args.model, text,
                                 os.environ.get("AIW_API_KEY", ""))
        res = ingest(repo, args.task_id, reply, args.model,
                     {"base_url": args.base_url, **info})
        print(f"recorded {repo.rel(res['run'])} in {info['seconds']} s")
        if res["knowledge"]:
            print("new observations (unverified): " + ", ".join(res["knowledge"]))
        if res["escalations"]:
            print("ESCALATED - task set to blocked: " + " | ".join(res["escalations"]))
        return 0

    if args.cmd == "promote":
        k = promote(repo, args.kid, args.status, args.by, args.evidence, args.source,
                    args.test, args.superseded_by, args.review_by, args.confidence)
        print(f"{k.id} is now {k.meta['status']}")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
