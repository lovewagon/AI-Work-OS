[CmdletBinding()]
param([switch]$Install)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
if (-not (Test-Path ".venv\Scripts\python.exe")) { py -3 -m venv .venv }
$Python = Join-Path $Root ".venv\Scripts\python.exe"
if ($Install) { & $Python -m pip install --upgrade pip; & $Python -m pip install -r requirements-skydive.txt }
Write-Host "SKYDIVE API: http://127.0.0.1:8765/docs" -ForegroundColor Cyan
& $Python -m uvicorn skydive.api:app --host 127.0.0.1 --port 8765
