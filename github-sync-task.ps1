param([switch]$Disable)

$ErrorActionPreference = 'Stop'
$taskName = 'Pramaan GitHub Sync'
$scriptPath = Join-Path $PSScriptRoot 'sync-github.ps1'
$existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existing -and -not ($existing.Actions.Arguments -like "*$scriptPath*")) {
    throw 'A different task already uses this name. No changes were made.'
}
if ($Disable) {
    if ($existing) {
        Stop-ScheduledTask -TaskName $taskName
        Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
    }
    Write-Output 'Pramaan automatic sync disabled.'
    return
}
if (-not (Test-Path -LiteralPath (Join-Path $PSScriptRoot '.git'))) {
    throw 'Initialize the Pramaan Git repository first.'
}
$git = Get-Command git -ErrorAction SilentlyContinue
$gitPath = if ($git) { $git.Source } else { 'C:\Program Files\Git\cmd\git.exe' }
$remote = & $gitPath -C $PSScriptRoot remote get-url origin
if ($LASTEXITCODE -ne 0 -or $remote -notmatch '^https://github\.com/[^/]+/Pramaan(?:\.git)?$') {
    throw 'Configure the GitHub Pramaan origin before enabling automatic sync.'
}
$powershell = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
$arguments = "-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$scriptPath`""
$action = New-ScheduledTaskAction -Execute $powershell -Argument $arguments
$user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $user
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -StartWhenAvailable
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName $taskName
Write-Output 'Pramaan automatic sync enabled for this Windows user.'
