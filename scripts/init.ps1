<#
    AI Work OS - init.ps1
    -----------------------------------------
    初期セットアップスクリプト
    Author : ChatGPT
    Version: 1.0
#>

$ErrorActionPreference = "Stop"

#=========================================================
# AI Work OS Root
#=========================================================

$Root = "C:\Users\User\Desktop\AI\AI-Work-OS"

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "        AI Work OS Initializer"
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

#=========================================================
# Root
#=========================================================

if (!(Test-Path $Root)) {
    New-Item -ItemType Directory -Path $Root | Out-Null
}

#=========================================================
# Folder List
#=========================================================

$Folders = @(
    "api",
    "agents",
    "config",
    "dashboard",
    "data",
    "docker",
    "docs",
    "logs",
    "models",
    "projects",
    "scripts",
    "tests",
    "backups",
    "workspace"
)

foreach ($Folder in $Folders) {

    $Path = Join-Path $Root $Folder

    if (!(Test-Path $Path)) {

        New-Item `
            -ItemType Directory `
            -Path $Path | Out-Null

        Write-Host "[CREATE] $Folder" -ForegroundColor Green

    }
    else {

        Write-Host "[OK] $Folder"

    }

}

#=========================================================
# Files
#=========================================================

$Files = @(
    ".env.example",
    ".gitignore",
    "README.md",
    "requirements.txt",
    "docker-compose.yml",
    "pyproject.toml"
)

foreach ($File in $Files) {

    $Path = Join-Path $Root $File

    if (!(Test-Path $Path)) {

        New-Item `
            -ItemType File `
            -Path $Path | Out-Null

        Write-Host "[CREATE] $File" -ForegroundColor Yellow

    }
    else {

        Write-Host "[OK] $File"

    }

}

#=========================================================
# scripts
#=========================================================

$ScriptFiles = @(
    "init.ps1",
    "start.ps1",
    "stop.ps1",
    "restart.ps1",
    "status.ps1",
    "health.ps1",
    "backup.ps1",
    "update.ps1",
    "clean.ps1"
)

foreach ($Script in $ScriptFiles) {

    $Path = Join-Path "$Root\scripts" $Script

    if (!(Test-Path $Path)) {

        New-Item `
            -ItemType File `
            -Path $Path | Out-Null

        Write-Host "[CREATE] scripts\$Script" -ForegroundColor Cyan

    }
    else {

        Write-Host "[OK] scripts\$Script"

    }

}

Write-Host ""
Write-Host "=========================================" -ForegroundColor Green
Write-Host " AI Work OS Initialized Successfully!"
Write-Host "=========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Root : $Root"
Write-Host ""