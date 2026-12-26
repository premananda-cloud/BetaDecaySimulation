# Windows entry point. The simulator runs inside WSL2.
# Usage (PowerShell, from the repository root): .\scripts\setup.ps1
$ErrorActionPreference = "Stop"

wsl.exe --status *> $null
if ($LASTEXITCODE -ne 0) {
    $reply = Read-Host "WSL is not installed. Install it now? (needs administrator) [y/N]"
    if ($reply -notmatch "^[Yy]$") { exit 1 }
    wsl.exe --install
    Write-Host "Restart Windows, finish the Linux user setup, then run this script again."
    exit 0
}

Set-Location (Split-Path -Parent $PSScriptRoot)
wsl.exe bash ./scripts/setup.sh
exit $LASTEXITCODE
