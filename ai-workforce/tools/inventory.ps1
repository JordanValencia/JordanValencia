# inventory.ps1 - read-only PC inventory for the AI Workforce project (task T-0003)
#
# What it does: reads system information and writes ONE text file next to this
# script (inventory-YYYY-MM-DD.txt). It changes no setting, installs nothing and
# needs no administrator rights. It deliberately leaves out serial numbers, the
# computer name and user names.
#
# Run from PowerShell in this folder:
#   powershell -ExecutionPolicy Bypass -File .\inventory.ps1
# (-ExecutionPolicy Bypass applies to this one run only; it changes no setting.)
#
# Status: written without access to a Windows machine; not yet tested.
# If anything fails, the error text is written into the file - share that too.

$ErrorActionPreference = 'Continue'
$stamp = Get-Date -Format 'yyyy-MM-dd'
$out = Join-Path $PSScriptRoot "inventory-$stamp.txt"
$lines = New-Object System.Collections.Generic.List[string]
function Add-Line([string]$s) { $script:lines.Add($s) }
function Add-Section([string]$t) { Add-Line ''; Add-Line "== $t ==" }

Add-Line "AI Workforce PC inventory, $stamp (read-only, tools/inventory.ps1)"

Add-Section 'Operating system'
try {
    $os = Get-CimInstance Win32_OperatingSystem
    $cv = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
    Add-Line "Caption: $($os.Caption)"
    Add-Line "Version: $($os.Version) | DisplayVersion: $($cv.DisplayVersion) | Build: $($cv.CurrentBuild).$($cv.UBR)"
    Add-Line "Architecture: $($os.OSArchitecture)"
    Add-Line "Last boot: $($os.LastBootUpTime)"
    Add-Line 'ESU enrolment: check Settings > Update & Security > Windows Update (not readable by this script).'
} catch { Add-Line "error: $_" }

Add-Section 'CPU'
try {
    foreach ($c in Get-CimInstance Win32_Processor) {
        Add-Line "$("$($c.Name)".Trim()) | cores $($c.NumberOfCores) | threads $($c.NumberOfLogicalProcessors) | max $($c.MaxClockSpeed) MHz"
    }
} catch { Add-Line "error: $_" }

Add-Section 'Motherboard and BIOS'
try {
    $bb = Get-CimInstance Win32_BaseBoard
    Add-Line "Board: $($bb.Manufacturer) $($bb.Product) (version $($bb.Version))"
    $bios = Get-CimInstance Win32_BIOS
    Add-Line "BIOS: $($bios.Manufacturer) $($bios.SMBIOSBIOSVersion), released $($bios.ReleaseDate)"
} catch { Add-Line "error: $_" }

Add-Section 'Memory modules'
try {
    $total = 0
    foreach ($m in Get-CimInstance Win32_PhysicalMemory) {
        $gb = [math]::Round($m.Capacity / 1GB, 1)
        $total += $gb
        Add-Line "$($m.DeviceLocator) | $gb GB | rated $($m.Speed) MT/s | running $($m.ConfiguredClockSpeed) MT/s | $($m.Manufacturer) $("$($m.PartNumber)".Trim())"
    }
    Add-Line "Total: $total GB"
} catch { Add-Line "error: $_" }

Add-Section 'Physical disks'
try {
    foreach ($d in Get-PhysicalDisk) {
        Add-Line "$($d.FriendlyName) | $($d.MediaType) | $($d.BusType) | $([math]::Round($d.Size / 1GB)) GB | health: $($d.HealthStatus)"
    }
} catch { Add-Line "Get-PhysicalDisk not available: $_" }

Add-Section 'Volumes'
try {
    foreach ($v in (Get-Volume | Where-Object { $_.DriveLetter })) {
        Add-Line "$($v.DriveLetter): '$($v.FileSystemLabel)' | $($v.FileSystem) | $([math]::Round($v.Size / 1GB)) GB total | $([math]::Round($v.SizeRemaining / 1GB)) GB free"
    }
} catch { Add-Line "error: $_" }

Add-Section 'GPUs (Windows view)'
try {
    foreach ($g in Get-CimInstance Win32_VideoController) {
        # PNPDeviceID contains the SUBSYS code that identifies the exact partner card.
        Add-Line "$($g.Name) | driver $($g.DriverVersion) | $($g.PNPDeviceID)"
    }
} catch { Add-Line "error: $_" }

Add-Section 'GPUs (nvidia-smi)'
$smi = Get-Command nvidia-smi -ErrorAction SilentlyContinue
if (-not $smi) {
    $candidate = Join-Path $env:SystemRoot 'System32\nvidia-smi.exe'
    if (Test-Path $candidate) { $smi = $candidate }
}
if ($smi) {
    $fields = 'index,name,pci.bus_id,driver_version,vbios_version,memory.total,memory.used,' +
              'pcie.link.gen.current,pcie.link.gen.max,pcie.link.width.current,pcie.link.width.max,' +
              'power.draw,power.limit,power.max_limit,temperature.gpu,fan.speed,utilization.gpu'
    try { foreach ($l in (& $smi "--query-gpu=$fields" '--format=csv' 2>&1)) { Add-Line "$l" } }
    catch { Add-Line "error: $_" }
    Add-Line ''
    Add-Line 'GPU topology (how the cards connect):'
    try { foreach ($l in (& $smi 'topo' '-m' 2>&1)) { Add-Line "$l" } }
    catch { Add-Line "error: $_" }
    Add-Line ''
    Add-Line 'Note: at idle the PCIe link usually drops to Gen1 to save power.'
    Add-Line 'Run this script again while a GPU is busy to see the real link generation.'
} else {
    Add-Line 'nvidia-smi not found (NVIDIA driver missing, or not on PATH).'
}

Add-Section 'Power plan'
try { foreach ($l in (& powercfg /getactivescheme 2>&1)) { Add-Line "$l" } } catch { Add-Line "error: $_" }

Add-Section 'Software needed later (presence only; nothing is run)'
foreach ($name in 'python', 'py', 'git') {
    $cmd = Get-Command $name -ErrorAction SilentlyContinue
    if ($cmd) {
        $note = ''
        if ("$($cmd.Source)" -like '*WindowsApps*') { $note = ' (Microsoft Store shortcut, probably not a real install)' }
        Add-Line "${name}: $($cmd.Source)$note"
    } else {
        Add-Line "${name}: not found"
    }
}

Add-Section 'Not readable by software - fill in by hand'
Add-Line 'PSU brand / model / wattage: '
Add-Line 'PCIe power cables on the PSU (count, 6 or 8 pin): '
Add-Line 'Which GPU is in which slot (top / middle / bottom): '
Add-Line 'M.2 slots in use (M2_1 / M2_2 / none): '

$lines | Set-Content -Path $out -Encoding UTF8
Write-Host "Wrote $out"
Write-Host 'Read it before sharing. It contains no serial numbers, computer name or user names.'
