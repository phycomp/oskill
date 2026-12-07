# rmbkgrnd-windows / trim.ps1
# 可還原的背景程式整理器。預設為 dry-run（只印計畫、只做備份）；
# 加 -Apply 才真的移除 Run 值、改服務啟動類型、停用排程工作、結束程序。
#
# 範例（dry-run）：
#   powershell.exe -NoProfile -ExecutionPolicy Bypass -File trim.ps1 `
#     -StartupNames 'LINE','Teams' -Services 'GoogleUpdaterServiceX' -Tasks '\RTKCPL' -Processes 'LINE'
# 真正套用（HKLM/服務/排程需管理員）：
#   ... -Apply
#
# 設計原則：
# 1. 一律先備份（Run 機碼 .reg、服務原 StartMode json、排程工作 xml）再做任何變更。
# 2. 服務只降到 Manual（不是 Disabled），需要時仍可手動啟動。
# 3. 排程工作只停用（Disable），不刪除。
# 4. 只「移除 Run 值」，不改 StartupApproved 的 byte 陣列（Task Manager 的狀態較脆弱）。

param(
    [switch]$Apply,
    [string[]]$StartupNames = @(),
    [string[]]$Services = @(),
    [string[]]$Tasks = @(),
    [string[]]$Processes = @(),
    [string]$BackupDir = (Join-Path $env:USERPROFILE 'Desktop\win-bg-backup')
)

$ErrorActionPreference = 'Continue'
# -File 模式下 'A,B' 會是單一字串；統一拆開，讓 -StartupNames LINE,Teams 與 LINE Teams 都可用。
$StartupNames = @($StartupNames | ForEach-Object { $_ -split ',' } | Where-Object { $_ -ne '' })
$Services     = @($Services     | ForEach-Object { $_ -split ',' } | Where-Object { $_ -ne '' })
$Tasks        = @($Tasks        | ForEach-Object { $_ -split ',' } | Where-Object { $_ -ne '' })
$Processes    = @($Processes    | ForEach-Object { $_ -split ',' } | Where-Object { $_ -ne '' })
New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$log = Join-Path $BackupDir ("trim-" + $stamp + ".log")
$mode = if ($Apply) { 'APPLY' } else { 'DRY-RUN' }
function L($m) { $m | Out-File -FilePath $log -Append -Encoding UTF8; Write-Output $m }
L ("mode=" + $mode + " backup=" + $BackupDir)

# ---------- 1. BACKUP ----------
L ''
L '=== BACKUP ==='
$runKeys = @(
    'HKCU\Software\Microsoft\Windows\CurrentVersion\Run',
    'HKLM\Software\Microsoft\Windows\CurrentVersion\Run',
    'HKLM\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run'
)
foreach ($k in $runKeys) {
    $f = Join-Path $BackupDir (($k -replace '[\\:]', '_') + '.reg')
    $null = reg.exe export $k $f /y 2>&1
    if (Test-Path $f) { L ("reg backup  " + $f) } else { L ("reg backup SKIP (missing key) " + $k) }
}

$svcBefore = @()
foreach ($n in $Services) {
    $s = Get-CimInstance Win32_Service -Filter ("Name='" + $n + "'")
    if ($s) { $svcBefore += [pscustomobject]@{ Name = $n; StartMode = $s.StartMode; State = $s.State; PathName = $s.PathName } }
    else { L ("service not found: " + $n) }
}
$svcJson = Join-Path $BackupDir ("services-before-" + $stamp + ".json")
$svcBefore | ConvertTo-Json -Depth 3 | Set-Content -Encoding UTF8 $svcJson
L ("services backup " + $svcJson)

foreach ($t in $Tasks) {
    $path = Split-Path $t; if (-not $path) { $path = '\' }
    $name = Split-Path $t -Leaf
    $task = Get-ScheduledTask -TaskPath $path -TaskName $name -ErrorAction SilentlyContinue
    if ($task) {
        $xmlName = ($t -replace '[\\]', '_') + '.xml'
        try {
            Export-ScheduledTask -TaskPath $task.TaskPath -TaskName $task.TaskName |
                Set-Content -Encoding UTF8 (Join-Path $BackupDir $xmlName)
            L ("task backup   " + (Join-Path $BackupDir $xmlName) + "  (Enabled=" + $task.Settings.Enabled + ")")
        } catch { L ("task backup FAIL " + $t + " : " + $_.Exception.Message) }
    } else { L ("task not found: " + $t) }
}

# ---------- 2. PLAN / APPLY ----------
L ''
L '=== CHANGES ==='

foreach ($n in $Processes) {
    $ps = Get-Process -Name $n -ErrorAction SilentlyContinue
    if (-not $ps) { L ("proc  skip  " + $n + " (not running)"); continue }
    if ($Apply) {
        $ps | Stop-Process -Force -ErrorAction SilentlyContinue
        L ("proc  KILL  " + $n + " x" + @($ps).Count)
    } else { L ("proc  would kill " + $n + " x" + @($ps).Count) }
}

$targets = @(
    @{ Path = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'; Scope = 'HKCU' },
    @{ Path = 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Run'; Scope = 'HKLM' },
    @{ Path = 'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run'; Scope = 'HKLM' }
)
foreach ($name in $StartupNames) {
    $hit = $false
    foreach ($t in $targets) {
        if (Get-ItemProperty -Path $t.Path -Name $name -ErrorAction SilentlyContinue) {
            $hit = $true
            if ($Apply) {
                try {
                    Remove-ItemProperty -Path $t.Path -Name $name -Force -ErrorAction Stop
                    $still = Get-ItemProperty -Path $t.Path -Name $name -ErrorAction SilentlyContinue
                    if ($still) { L ("startup STILL PRESENT " + $t.Scope + "\" + $name + " (被保護/被拒)") }
                    else { L ("startup REMOVED " + $t.Scope + "\" + $name + " (verified)") }
                } catch { L ("startup FAIL " + $t.Scope + "\" + $name + " : " + $_.Exception.Message + " (需管理員)") }
            } else { L ("startup would remove " + $t.Scope + "\" + $name) }
        }
    }
    if (-not $hit) { L ("startup not found: " + $name) }
}

foreach ($n in $Services) {
    $s = Get-CimInstance Win32_Service -Filter ("Name='" + $n + "'")
    if (-not $s) { L ("svc   not found: " + $n); continue }
    if ($s.StartMode -eq 'Manual' -and $s.State -eq 'Stopped') { L ("svc   already Manual+Stopped: " + $n); continue }
    if ($Apply) {
        if ($s.State -eq 'Running') { Stop-Service -Name $n -Force -ErrorAction SilentlyContinue }
        Set-Service -Name $n -StartupType Manual -ErrorAction SilentlyContinue
        $s2 = Get-CimInstance Win32_Service -Filter ("Name='" + $n + "'")
        L ("svc   " + $n + " " + $s.StartMode + "/" + $s.State + " -> " + $s2.StartMode + "/" + $s2.State)
    } else { L ("svc   would set Manual + stop: " + $n + " (now " + $s.StartMode + "/" + $s.State + ")") }
}

foreach ($t in $Tasks) {
    $path = Split-Path $t; if (-not $path) { $path = '\' }
    $name = Split-Path $t -Leaf
    $task = Get-ScheduledTask -TaskPath $path -TaskName $name -ErrorAction SilentlyContinue
    if (-not $task) { L ("task  not found: " + $t); continue }
    if (-not $task.Settings.Enabled) { L ("task  already disabled: " + $t); continue }
    if ($Apply) {
        Disable-ScheduledTask -TaskPath $task.TaskPath -TaskName $task.TaskName -ErrorAction SilentlyContinue | Out-Null
        $t2 = Get-ScheduledTask -TaskPath $task.TaskPath -TaskName $task.TaskName
        L ("task  " + $t + " Enabled " + $task.Settings.Enabled + " -> " + $t2.Settings.Enabled)
    } else { L ("task  would disable: " + $t) }
}

L ''
L ('LOG ' + $log)
