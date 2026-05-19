# Assemble a clone-ready public repo folder.
#
# Run from the workspace root (the folder containing this script's parent).
# Produces: ../wcag-accessibility-analyzer-repo  (ready to `git init` and push).
#
# This script:
#   1. Creates the target folder (clean).
#   2. Copies the curated POC files from repo-public/.
#   3. Copies the source code: function_app.py, wcag/, Dockerfile,
#      requirements.txt, host.json, .dockerignore, tests/.
#   4. Does NOT copy customer-named docs, generated DOCX/PDF reports,
#      virtualenvs, caches, or large intermediate artifacts.

[CmdletBinding()]
param(
    [string] $Target = (Join-Path (Resolve-Path "..") "wcag-accessibility-analyzer-repo")
)

$ErrorActionPreference = "Stop"

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$publicDir = Join-Path $repoRoot "repo-public"

Write-Host "Source workspace : $repoRoot"
Write-Host "Public files dir : $publicDir"
Write-Host "Target repo dir  : $Target"
Write-Host ""

if (Test-Path $Target) {
    Write-Host "Target exists. Removing for a clean stage..." -ForegroundColor Yellow
    Remove-Item $Target -Recurse -Force
}
New-Item -ItemType Directory -Path $Target | Out-Null

# 1) Curated POC files (README, LICENSE, SECURITY, deploy/, docs/, samples/, .gitignore)
#    Exclude the staging script itself.
Write-Host "Copying curated POC files..." -ForegroundColor Cyan
Get-ChildItem -Path $publicDir -Force |
    Where-Object { $_.Name -ne "stage_repo.ps1" } |
    ForEach-Object { Copy-Item -Path $_.FullName -Destination $Target -Recurse -Force }

# 2) Source code (curated allow-list)
Write-Host "Copying source code (allow-list)..." -ForegroundColor Cyan
$sourceItems = @(
    "function_app.py",
    "wcag",
    "Dockerfile",
    "requirements.txt",
    "host.json",
    ".dockerignore",
    "tests"
)
foreach ($item in $sourceItems) {
    $src = Join-Path $repoRoot $item
    if (Test-Path $src) {
        Copy-Item -Path $src -Destination $Target -Recurse -Force
        Write-Host "  + $item"
    } else {
        Write-Host "  ! missing (skipped): $item" -ForegroundColor Yellow
    }
}

# 3) Strip pycache / venv just in case
Write-Host "Cleaning caches..." -ForegroundColor Cyan
Get-ChildItem -Path $Target -Recurse -Force -Include "__pycache__", ".pytest_cache", ".venv", "venv" -Directory -ErrorAction SilentlyContinue |
    ForEach-Object { Remove-Item $_.FullName -Recurse -Force }

# 4) Sanity check: warn if any obvious customer-named file slipped in
$bannedPatterns = @("Gilead", "Nick", "NICK_HANDOFF", "CLIENT_READY", "SME_ARCHITECTURE_BRIEF", "UNIFIED.docx")
Write-Host "Scanning for customer-named artifacts..." -ForegroundColor Cyan
$hits = @()
foreach ($p in $bannedPatterns) {
    $matches = Get-ChildItem -Path $Target -Recurse -Force -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match $p }
    if ($matches) { $hits += $matches }
}
if ($hits.Count -gt 0) {
    Write-Host "WARNING: customer-named files present in staged repo:" -ForegroundColor Red
    $hits | ForEach-Object { Write-Host "  - $($_.FullName)" }
} else {
    Write-Host "Clean. No customer-named artifacts detected." -ForegroundColor Green
}

Write-Host ""
Write-Host "Staged repo ready at: $Target" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Green
Write-Host "  1. cd `"$Target`""
Write-Host "  2. git init -b main"
Write-Host "  3. git add ."
Write-Host "  4. git commit -m `"Initial POC import (MIT)`""
Write-Host "  5. Create an empty PUBLIC repo on GitHub named: wcag-accessibility-analyzer"
Write-Host "  6. git remote add origin https://github.com/<your-username>/wcag-accessibility-analyzer.git"
Write-Host "  7. git push -u origin main"
