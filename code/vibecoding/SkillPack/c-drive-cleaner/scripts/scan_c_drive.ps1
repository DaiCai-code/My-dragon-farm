<#
  scan_c_drive.ps1
  READ-ONLY system drive diagnostics. This script never deletes, moves,
  or renames anything. It only measures sizes and reads configuration.

  Usage:
    powershell -NoProfile -ExecutionPolicy Bypass -File .\scan_c_drive.ps1
    powershell -NoProfile -ExecutionPolicy Bypass -File .\scan_c_drive.ps1 -Drive D

  Output sections:
    1. Volume baseline
    2. Top-level directory distribution
    3. Known cache targets
    4. Recycle bin (per SID, accurate)
    5. Environment facts (hibernation / pagefile / shadow copies)
    6. Processes locking caches
    7. Reconciliation: sum of parts vs used space
    8. Reclaimable estimate by risk tier

  Runtime: roughly 2-4 minutes (C:\Windows dominates).
#>

param(
    [string]$Drive = "C",
    [string]$UserProfilePath = $env:USERPROFILE
)

$ErrorActionPreference = 'Continue'
$script:c_drive = $Drive.ToUpper() + ":"

function Get-DirSize {
    param([string]$Path)
    if ([string]::IsNullOrWhiteSpace($Path)) { return $null }
    if (-not (Test-Path -LiteralPath $Path)) { return $null }
    $sum = (Get-ChildItem -LiteralPath $Path -Recurse -Force -File -ErrorAction SilentlyContinue |
            Measure-Object -Property Length -Sum).Sum
    if ($null -eq $sum) { return 0 }
    return [double]$sum
}

function Get-DirEntryCount {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { return 0 }
    return @(Get-ChildItem -LiteralPath $Path -Recurse -Force -File -ErrorAction SilentlyContinue).Count
}

function Format-Size {
    param($Bytes)
    if ($null -eq $Bytes) { return "n/a" }
    if ($Bytes -ge 1GB) { return ("{0:N2} GB" -f ($Bytes / 1GB)) }
    return ("{0:N1} MB" -f ($Bytes / 1MB))
}

function Write-Section {
    param([string]$Title)
    ""
    ("-" * 66)
    "  " + $Title
    ("-" * 66)
}

# ------------------------------------------------------------------
Write-Section "1. VOLUME BASELINE"
# ------------------------------------------------------------------
try {
    $vol = Get-PSDrive -Name $Drive -ErrorAction Stop
    $total = $vol.Used + $vol.Free
    "Total      : {0:N2} GB" -f ($total / 1GB)
    "Used       : {0:N2} GB" -f ($vol.Used / 1GB)
    "Free       : {0:N2} GB" -f ($vol.Free / 1GB)
    "Used pct   : {0:N1} %" -f ($vol.Used / $total * 100)
    $script:usedBytes = [double]$vol.Used
    $script:freeBytes = [double]$vol.Free
} catch {
    "Cannot read volume " + $Drive + ": " + $_.Exception.Message
    exit 1
}

""
"All drives (for quarantine target selection):"
Get-PSDrive -PSProvider FileSystem -ErrorAction SilentlyContinue |
    Where-Object { $null -ne $_.Used -and $null -ne $_.Free } |
    ForEach-Object {
        "  {0}:  free {1,9:N2} GB  total {2,9:N2} GB" -f $_.Name, ($_.Free / 1GB), (($_.Used + $_.Free) / 1GB)
    }

# ------------------------------------------------------------------
Write-Section "2. TOP-LEVEL DIRECTORIES"
# ------------------------------------------------------------------
$topLevel = @()
foreach ($name in @("Windows", "Users", "Program Files", "Program Files (x86)", "ProgramData", "Recovery")) {
    $p = Join-Path ($script:c_drive + "\") $name
    $s = Get-DirSize $p
    if ($null -eq $s) {
        "  {0,-26} not present" -f $name
    } else {
        "  {0,-26} {1}" -f $name, (Format-Size $s)
        $topLevel += [PSCustomObject]@{ Name = $name; Bytes = $s }
    }
}

# ------------------------------------------------------------------
Write-Section "3. KNOWN CACHE TARGETS"
# ------------------------------------------------------------------
$L = $env:LOCALAPPDATA
$R = $env:APPDATA
$cacheTargets = [ordered]@{
    "TIER1 Edge ServiceWorker"   = (Join-Path $L "Microsoft\Edge\User Data\Default\Service Worker")
    "TIER1 Edge Cache"           = (Join-Path $L "Microsoft\Edge\User Data\Default\Cache")
    "TIER1 Edge Code Cache"      = (Join-Path $L "Microsoft\Edge\User Data\Default\Code Cache")
    "TIER1 Chrome Cache"         = (Join-Path $L "Google\Chrome\User Data\Default\Cache")
    "TIER1 Chrome Code Cache"    = (Join-Path $L "Google\Chrome\User Data\Default\Code Cache")
    "TIER1 Chrome ServiceWorker" = (Join-Path $L "Google\Chrome\User Data\Default\Service Worker")
    "TIER1 NetEase Music Cache"  = (Join-Path $L "NetEase\CloudMusic\Cache")
    "TIER1 User Temp"            = (Join-Path $L "Temp")
    "TIER1 Windows Temp"         = (Join-Path $script:c_drive "\Windows\Temp")
    "TIER2 JetBrains Local"      = (Join-Path $L "JetBrains")
    "TIER2 uv cache"             = (Join-Path $L "uv\cache")
    "TIER2 pnpm store"           = (Join-Path $L "pnpm")
    "TIER2 npm cache"            = (Join-Path $L "npm-cache")
    "TIER2 Docker data"          = (Join-Path $L "Docker")
    "NEVER Windows Installer"    = (Join-Path $script:c_drive "\Windows\Installer")
    "NEVER WinSxS"               = (Join-Path $script:c_drive "\Windows\WinSxS")
}

$tier1Total = 0
$tier2Total = 0
foreach ($k in $cacheTargets.Keys) {
    $s = Get-DirSize $cacheTargets[$k]
    if ($null -eq $s -or $s -eq 0) {
        "  {0,-28} -" -f $k
    } else {
        "  {0,-28} {1}" -f $k, (Format-Size $s)
        if ($k -like "TIER1*") { $tier1Total += $s }
        if ($k -like "TIER2*") { $tier2Total += $s }
    }
}

""
"Updater / leftover installer directories (TIER1):"
$updaters = Get-ChildItem -LiteralPath $L -Force -Directory -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -match 'updater|update-cache|Installers' }
if ($updaters) {
    foreach ($u in $updaters) {
        $s = Get-DirSize $u.FullName
        "  {0,-28} {1}" -f $u.Name, (Format-Size $s)
        $tier1Total += $s
    }
} else {
    "  none"
}

# ------------------------------------------------------------------
Write-Section "4. RECYCLE BIN (per SID)"
# ------------------------------------------------------------------
$rbRoot = Join-Path ($script:c_drive + "\") '$Recycle.Bin'
$rbTotal = 0
$allData = @()

$rbSidDir = $null
try {
    $sid = [System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value
    if (-not [string]::IsNullOrWhiteSpace($sid)) { $rbSidDir = $rbRoot + "\" + $sid }
} catch {
    $rbSidDir = $null
}

$rbRootExists = $false
try { $rbRootExists = [System.IO.Directory]::Exists($rbRoot) } catch { $rbRootExists = $false }

$sids = @()
if ($rbRootExists) {
    $sids = @(Get-ChildItem -LiteralPath $rbRoot -Force -Directory -ErrorAction SilentlyContinue)
}
if ($sids.Count -eq 0 -and -not [string]::IsNullOrWhiteSpace($rbSidDir)) {
    $sidDirExists = $false
    try { $sidDirExists = [System.IO.Directory]::Exists($rbSidDir) } catch { $sidDirExists = $false }
    if ($sidDirExists) {
        $sids = @(Get-Item -LiteralPath $rbSidDir -Force -ErrorAction SilentlyContinue)
        "  (root not listable; reading current user SID directly)"
    }
}

if ($sids.Count -eq 0) {
    if ($rbRootExists) {
        "  empty (no per-user recycle folder present)"
    } else {
        "  not readable in this context (restricted child-process token or sandbox)."
        "  Fix: call this script from the host PowerShell session directly, or run elevated."
    }
    "  Cross-check: used space minus sum of parts (section 7) still exposes a hidden bin."
} else {
    foreach ($d in $sids) {
        $dataFiles = @(Get-ChildItem -LiteralPath $d.FullName -Recurse -Force -File -ErrorAction SilentlyContinue |
                       Where-Object { $_.Name -like '$R*' })
        $sz = ($dataFiles | Measure-Object -Property Length -Sum).Sum
        if ($null -eq $sz) { $sz = 0 }
        $rbTotal += $sz
        $allData += $dataFiles
        "  {0}" -f $d.Name
        "      {0}  ({1} items)" -f (Format-Size $sz), $dataFiles.Count
    }
    if ($allData.Count -gt 0) {
        ""
        "Extension breakdown (top 8):"
        $allData |
            Group-Object Extension |
            Sort-Object { ($_.Group | Measure-Object -Property Length -Sum).Sum } -Descending |
            Select-Object -First 8 |
            ForEach-Object {
                $g = ($_.Group | Measure-Object -Property Length -Sum).Sum
                $label = $_.Name
                if ([string]::IsNullOrWhiteSpace($label)) { $label = "(no extension)" }
                "    {0,-18} {1,6} items  {2}" -f $label, $_.Count, (Format-Size $g)
            }
    }
    "  TOTAL: " + (Format-Size $rbTotal)
}

# ------------------------------------------------------------------
Write-Section "5. ENVIRONMENT FACTS"
# ------------------------------------------------------------------
"Hibernation:"
$hibEn = $null
try {
    $hibEn = (Get-ItemProperty -Path 'HKLM:\SYSTEM\CurrentControlSet\Control\Power' -Name HibernateEnabled -ErrorAction Stop).HibernateEnabled
} catch {
    $hibEn = $null
}
if ($hibEn -eq 1) {
    "  ENABLED - hiberfil.sys may occupy several GB at the drive root"
} elseif ($hibEn -eq 0) {
    "  DISABLED - nothing to reclaim here (ignore tutorials that tell you to disable it)"
} else {
    "  unknown (registry not readable by this account)"
}

""
"Pagefile:"
$pf = Get-CimInstance Win32_PageFileUsage -ErrorAction SilentlyContinue
if ($pf) {
    foreach ($p in $pf) { "  {0}  {1} MB" -f $p.Name, $p.CurrentUsage }
} else {
    "  none reported"
}

""
"Shadow copies / restore points:"
$sc = Get-CimInstance Win32_ShadowCopy -ErrorAction SilentlyContinue
if ($sc) { "  " + @($sc).Count + " shadow copy(ies) found" } else { "  none" }

""
"Potential root-level system files:"
$rootFound = $false
foreach ($f in @("hiberfil.sys", "pagefile.sys", "swapfile.sys")) {
    $fp = Join-Path ($script:c_drive + "\") $f
    if (Test-Path -LiteralPath $fp) {
        $i = Get-Item -LiteralPath $fp -Force -ErrorAction SilentlyContinue
        if ($i) {
            $rootFound = $true
            "  {0,-16} {1}" -f $f, (Format-Size $i.Length)
        }
    }
}
if (-not $rootFound) {
    "  none on this drive (pagefile/hibernation are elsewhere or disabled)"
}

# ------------------------------------------------------------------
Write-Section "6. PROCESSES LOCKING CACHES"
# ------------------------------------------------------------------
$procNames = @("msedge", "chrome", "firefox", "cloudmusic", "QQMusic", "Code", "idea64", "pycharm64")
$any = $false
foreach ($n in $procNames) {
    $ps = @(Get-Process -Name $n -ErrorAction SilentlyContinue)
    if ($ps.Count -gt 0) {
        $any = $true
        "  {0,-14} {1} process(es) running" -f $n, $ps.Count
    }
}
if (-not $any) { "  none of the tracked apps are running" }

# ------------------------------------------------------------------
Write-Section "7. RECONCILIATION"
# ------------------------------------------------------------------
$partsSum = 0
foreach ($t in $topLevel) { $partsSum += $t.Bytes }
$partsSum += $rbTotal
"  Sum of measured parts : " + (Format-Size $partsSum)
"  Reported used space  : " + (Format-Size $script:usedBytes)
$diff = $script:usedBytes - $partsSum
"  Unexplained diff     : " + (Format-Size $diff)
""
if ([math]::Abs($diff) -gt 10GB) {
    "  WARNING: diff exceeds 10 GB. Locate the hidden consumer before cleaning."
    "  Check order: recycle bin -> shadow copies -> snapshot/backup dirs -> permission-denied dirs."
} else {
    "  Within normal range (metadata / MFT / inaccessible dirs / junction double-counts)."
    "  Typical noise on a 100-200 GB volume is 3-8 GB."
}

# ------------------------------------------------------------------
Write-Section "8. RECLAIMABLE ESTIMATE"
# ------------------------------------------------------------------
"  TIER1 (safe, caches rebuild)     : " + (Format-Size $tier1Total)
"  TIER2 (rebuild cost, ask first)  : " + (Format-Size $tier2Total)
"  Recycle bin (irreversible)       : " + (Format-Size $rbTotal)
""
"  NOTE: WinSxS size is hardlink-inflated. Real reclaim requires elevated DISM."
"  NOTE: If a host app is running with file-snapshot enabled, deleting files may"
"        create equivalent backups on the same drive. Quit it before cleaning."
""
"Scan complete. No files were modified."
