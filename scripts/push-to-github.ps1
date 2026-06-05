# Run after: gh auth login (one-time)
$ErrorActionPreference = "Stop"
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

Set-Location $PSScriptRoot\..

gh auth status | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Not logged in. Run: gh auth login" -ForegroundColor Red
    exit 1
}

$exists = gh repo view Muhammed-basil-p/sentinel-securecode 2>$null
if ($LASTEXITCODE -ne 0) {
    gh repo create sentinel-securecode --public `
        --description "Source code security analyzer with scoring and SQLi remediation" `
        --source . --remote origin
}

git branch -M main
git push -u origin main

Write-Host "`nDone! https://github.com/Muhammed-basil-p/sentinel-securecode" -ForegroundColor Green
