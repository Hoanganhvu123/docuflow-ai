# Start Docuflow Ai development services (Windows PowerShell)
$ErrorActionPreference = 'Stop'
Write-Host 'Ensure PyForge is running at http://127.0.0.1:7130' -ForegroundColor Cyan
Set-Location (Split-Path -Parent $PSScriptRoot)
uv run --directory apps/api uvicorn src.main:app --reload --host 127.0.0.1 --port 8100
