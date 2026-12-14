$ErrorActionPreference = "Stop"
Write-Host "JARVIS V11.0 preflight" -ForegroundColor Cyan
$backend = Join-Path $PSScriptRoot "..\backend"
if (-not (Test-Path (Join-Path $backend "app\main.py"))) { throw "backend\app\main.py not found" }
if (-not (Test-Path (Join-Path $backend ".env"))) { Write-Warning "backend\.env is missing. Create it from backend\.env.example and set fresh local secrets." }
try {
  $tags = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 4
  Write-Host "Ollama is reachable. Installed models:" -ForegroundColor Green
  $tags.models | ForEach-Object { Write-Host (" - " + $_.name) }
} catch {
  Write-Warning "Ollama is not reachable at 127.0.0.1:11434. Start Ollama before testing AI features."
}
Write-Host "Preflight complete. This does not prove full application or iPhone acceptance." -ForegroundColor Yellow
