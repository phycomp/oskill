# rmbkgrnd-windows / audit.ps1
# 唯讀盤點 Windows 11 背景程式，輸出 UTF-8 報告檔（不在 console 印大表）。
# 用法：
#   powershell.exe -NoProfile -ExecutionPolicy Bypass -File audit.ps1 -Out C:\Temp\bg-audit.txt
# 從 WSL 呼叫時，輸出路徑用 Windows 路徑；讀回時記得 tr -d '\0\r'。

param(
    [string]$Out = (Join-Path $env:USERPROFILE 'Desktop\bg-audit.txt')
)

$ErrorActionPreference = 'SilentlyContinue'
$lines = New-Object System.Collections.Generic.List[string]
function W($m) { $lines.Add([string]$m) }

function Section($t) { W ''; W ("===== " + $t + " =====") }

W ("AUDIT " + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'))
W ("HOST " + $env:COMPUTERNAME + " / user=" + $env:USERNAME)
$os = Get-CimInstance Win32_OperatingSystem
W ("OS " + $os.Caption + " " + $os.Version)
W ("RAM totalGB={0} freeGB={1}" -f [math]::Round($os.TotalVisibleMemorySize/1MB,2), [math]::Round($os.FreePhysicalMemory/1MB,2))

Section 'HKLM POLICIES（先確認不是 IT／安裝程式託管）'
$pol = Get-ChildItem 'HKLM:\SOFTWARE\Policies' -ErrorAction SilentlyContinue
if ($pol) {
    foreach ($p in $pol) {
        W ("  " + $p.PSPath.Replace('Microsoft.PowerShell.Core\Registry::', ''))
        Get-ChildItem $p.PSPath -ErrorAction SilentlyContinue | ForEach-Object {
            $valNames = (Get-ItemProperty $_.PSPath -ErrorAction SilentlyContinue).PSObject.Properties |
                Where-Object { $_.Name -notmatch '^PS' } | ForEach-Object { $_.Name }
            $v = if ($valNames) { ' [' + ($valNames -join ',') + ']' } else { '' }
            W ("    " + $_.PSChildName + $v)
        }
    }
} else { W '  （無政策子機碼）' }

Section 'STARTUP COMMANDS (Win32_StartupCommand)'
Get-CimInstance Win32_StartupCommand |
    Select-Object Name, Location, User, Command |
    ForEach-Object { W ("{0} | {1} | {2} | {3}" -f $_.Name, $_.Location, $_.User, $_.Command) }

Section 'REGISTRY RUN KEYS'
$runKeys = @(
    'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run',
    'HKCU:\Software\Microsoft\Windows\CurrentVersion\RunOnce',
    'HKLM:\Software\Microsoft\Windows\CurrentVersion\Run',
    'HKLM:\Software\Microsoft\Windows\CurrentVersion\RunOnce',
    'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run',
    'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\RunOnce'
)
foreach ($k in $runKeys) {
    if (Test-Path $k) {
        W ("--- " + $k)
        (Get-ItemProperty $k).PSObject.Properties |
            Where-Object { $_.Name -notmatch '^PS' } |
            ForEach-Object { W ("  " + $_.Name + " = " + $_.Value) }
    }
}

Section 'STARTUP APPROVED (Task Manager enable state; 03=enabled 02/04=disabled)'
foreach ($k in @(
    'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run',
    'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\StartupFolder',
    'HKLM:\Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run',
    'HKLM:\Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\StartupFolder')) {
    if (Test-Path $k) {
        W ("--- " + $k)
        (Get-ItemProperty $k).PSObject.Properties |
            Where-Object { $_.Name -notmatch '^PS' } |
            ForEach-Object {
                $v = $_.Value
                $state = if ($v.Length -gt 0 -and (($v[0] -band 1) -eq 1)) { 'ENABLED' } else { 'DISABLED' }
                W ("  {0} = {1}" -f $_.Name, $state)
            }
    }
}

Section 'STARTUP FOLDERS'
foreach ($f in @([Environment]::GetFolderPath('Startup'), [Environment]::GetFolderPath('CommonStartup'))) {
    W ("--- " + $f)
    Get-ChildItem -LiteralPath $f -Force | ForEach-Object { W ("  " + $_.Name) }
}

Section 'NON-MICROSOFT SCHEDULED TASKS (logon/boot triggers)'
Get-ScheduledTask |
    Where-Object { $_.TaskPath -notlike '\Microsoft\*' } |
    Where-Object { ($_.Triggers | Where-Object { $_.CimClass.CimClassName -match 'LogonTrigger|BootTrigger' }) } |
    ForEach-Object {
        $act = ($_.Actions | ForEach-Object { $_.Execute + ' ' + $_.Arguments }) -join ' | '
        W ("{0}{1} | Enabled={2} | State={3} | {4}" -f $_.TaskPath, $_.TaskName, $_.Settings.Enabled, $_.State, $act)
    }

Section 'AUTO SERVICES (non-Windows path) — CSV'
$svc = Get-CimInstance Win32_Service |
    Where-Object { $_.StartMode -eq 'Auto' -and $_.PathName -and $_.PathName -notmatch '(?i)\\Windows\\' }
foreach ($s in $svc) { W ("{0} | {1} | {2} | {3}" -f $s.Name, $s.State, $s.StartMode, $s.PathName) }

Section 'AUTO SERVICES (Windows path, non-defender) — quick view'
Get-CimInstance Win32_Service |
    Where-Object { $_.StartMode -eq 'Auto' -and $_.State -eq 'Running' -and $_.PathName -match '(?i)\\Windows\\' } |
    ForEach-Object { W ("{0} | {1}" -f $_.Name, $_.PathName) }

Section 'MEMORY BY PROCESS GROUP (top 25)'
Get-Process | Group-Object Name | ForEach-Object {
    [pscustomobject]@{
        Name  = $_.Name
        Count = $_.Count
        MB    = [math]::Round((($_.Group | Measure-Object WorkingSet64 -Sum).Sum)/1MB, 1)
    }
} | Sort-Object MB -Descending | Select-Object -First 25 |
    ForEach-Object { W ("{0,-28} x{1,-4} {2} MB" -f $_.Name, $_.Count, $_.MB) }

Section 'WSL2 (vmmem) — 別把代理自己殺掉'
$vm = Get-Process vmmem* -ErrorAction SilentlyContinue
if ($vm) {
    foreach ($p in $vm) { W ("{0} pid={1} MB={2}" -f $p.Name, $p.Id, [math]::Round($p.WorkingSet64/1MB,1)) }
    $cfg = Join-Path $env:USERPROFILE '.wslconfig'
    if (Test-Path $cfg) { W '--- .wslconfig ---'; Get-Content $cfg | ForEach-Object { W $_ } }
    else { W '.wslconfig 不存在（WSL2 沒有記憶體上限）' }
} else { W 'vmmem 未執行' }

Section 'WEBVIEW2 HOSTS (which app owns the WebView2 trees)'
Get-CimInstance Win32_Process -Filter "Name='msedgewebview2.exe'" | ForEach-Object {
    $p = Get-CimInstance Win32_Process -Filter ("ProcessId=" + $_.ParentProcessId)
    $root = $p
    while ($root -and $root.Name -eq 'msedgewebview2.exe') {
        $root = Get-CimInstance Win32_Process -Filter ("ProcessId=" + $root.ParentProcessId)
    }
    W ("pid={0} parent={1} root={2} MB={3}" -f $_.ProcessId, $p.Name, $root.Name, [math]::Round($_.WorkingSetSize/1MB,1))
}

Section 'AV PRODUCTS'
Get-CimInstance -Namespace root/SecurityCenter2 -ClassName AntiVirusProduct |
    ForEach-Object { W ("{0} | state={1}" -f $_.displayName, $_.productState) }

$lines | Set-Content -Path $Out -Encoding UTF8
Write-Output ("REPORT " + $Out)
