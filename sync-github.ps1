param(
    [switch]$Once,
    [ValidateRange(15, 3600)]
    [int]$IntervalSeconds = 60
)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
Set-Location -LiteralPath $PSScriptRoot
$gitCommand = Get-Command git -ErrorAction SilentlyContinue
$git = if ($gitCommand) { $gitCommand.Source } else { 'C:\Program Files\Git\cmd\git.exe' }
if (-not (Test-Path -LiteralPath $git)) { throw 'Git for Windows is required.' }
if (-not (Test-Path -LiteralPath '.git')) { throw 'Initialize the Pramaan Git repository first.' }
$log = Join-Path (Resolve-Path -LiteralPath '.git').Path 'pramaan-sync.log'

function Write-SyncLog {
    param([string]$Message)
    $line = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $Message"
    Write-Output $line
    Add-Content -LiteralPath $log -Value $line
}

do {
    try {
        $branch = (& $git branch --show-current).Trim()
        if ($LASTEXITCODE -ne 0 -or $branch -ne 'main') {
            throw 'Sync requires the main branch. No changes were pushed.'
        }
        $remote = & $git remote get-url origin
        if ($LASTEXITCODE -ne 0 -or $remote -notmatch '^https://github\.com/[^/]+/Pramaan(?:\.git)?$') {
            throw 'The origin remote must be the GitHub Pramaan repository.'
        }
        $changes = & $git status --porcelain
        if ($LASTEXITCODE -ne 0) { throw 'Could not read Git status.' }
        if ($changes) {
            & $git add -A -- .
            if ($LASTEXITCODE -ne 0) { throw 'Could not stage changes.' }
            & $git diff --cached --quiet
            if ($LASTEXITCODE -eq 1) {
                & $git commit -m "Auto sync $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
                if ($LASTEXITCODE -ne 0) { throw 'Could not commit changes.' }
                Write-SyncLog 'Committed local changes.'
            } elseif ($LASTEXITCODE -ne 0) { throw 'Could not inspect staged changes.' }
        }
        $ahead = & $git rev-list --count 'origin/main..HEAD' 2>$null
        $hasUpstream = $LASTEXITCODE -eq 0
        if (-not $hasUpstream -or [int]$ahead -gt 0) {
            & $git push --set-upstream origin main
            if ($LASTEXITCODE -ne 0) { throw 'Push failed. Check sign-in or resolve remote changes before retrying.' }
            Write-SyncLog 'Pushed main to GitHub.'
        }
    } catch {
        Write-SyncLog $_.Exception.Message
        if ($Once) { throw }
    }
    if (-not $Once) { Start-Sleep -Seconds $IntervalSeconds }
} while (-not $Once)
