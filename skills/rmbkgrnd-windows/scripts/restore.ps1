# rmbkgrnd-windows / restore.ps1
# 把 trim.ps1 的備份還原：Run 機碼 .reg、服務 StartMode json、排程工作 xml。
# 預設 dry-run；加 -Apply 才寫入。HKLM/服務/排程需管理員。
#
# 用法：
#   powershell.exe -NoProfile -ExecutionPolicy Bypass -File restore.ps1 -BackupDir C:\Users\<user>\Desktop\win-bg-backup -Apply

param(
    [string]$BackupDir = (Join-Path $env:USERPROFILE 'Desktop\win-bg-backup'),
    [switch]$Apply
)

$ErrorActionPreference = 'Continue'
$mode = if ($Apply) { 'APPLY' } else { 'DRY-RUN' }
function L($m) { Write-Output ($m) }

if (-not (Test-Path $BackupDir)) { L ("backup dir missing: " + $BackupDir); exit 1 }
L ("mode=" + $mode + " backup=" + $BackupDir)

L ''
L '=== Registry Run 備份 (.reg) ==='
Get-ChildItem -Path $BackupDir -Filter '*.reg' | ForEach-Object {
    if ($Apply) {
        $r = reg.exe import $_.FullName 2>&1
        L ("import " + $_.Name + " -> exit " + $LASTEXITCODE)
    } else { L ("would import " + $_.Name) }
}

L ''
L '=== 服務 StartMode 還原 ==='
Get-ChildItem -Path $BackupDir -Filter 'services-before-*.json' | Sort-Object LastWriteTime | ForEach-Object {
    $rows = Get-Content $_.FullName -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($r in @($rows)) {
        $cur = Get-CimInstance Win32_Service -Filter ("Name='" + $r.Name + "'")
        if (-not $cur) { L ("svc missing now: " + $r.Name); continue }
        if ($Apply) {
            Set-Service -Name $r.Name -StartupType $r.StartMode -ErrorAction SilentlyContinue
            $c2 = Get-CimInstance Win32_Service -Filter ("Name='" + $r.Name + "'")
            L ("svc " + $r.Name + " " + $cur.StartMode + " -> " + $c2.StartMode)
        } else { L ("would set " + $r.Name + " -> " + $r.StartMode) }
    }
}

L ''
L '=== 排程工作還原 (重新註冊 xml) ==='
Get-ChildItem -Path $BackupDir -Filter '*.xml' | ForEach-Object {
    try {
        $xml = Get-Content $_.FullName -Raw -Encoding UTF8
        if ($Apply) {
            Register-ScheduledTask -Xml $xml -Force | Out-Null
            L ("re-registered " + $_.Name)
        } else { L ("would re-register " + $_.Name) }
    } catch { L ("FAIL " + $_.Name + " : " + $_.Exception.Message) }
}

L ''
L '提醒：App 內建的「開機啟動」開關（LINE/Teams/Chrome 設定）必須在 App 裡關，否則下次啟動會把 Run 值加回來。'
