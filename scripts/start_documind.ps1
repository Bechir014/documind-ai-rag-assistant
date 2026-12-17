$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"
$ollama = "C:\Users\bechi\AppData\Local\OllamaPortable\ollama.exe"

if (-not (Test-Path -LiteralPath $python)) {
    throw "Python virtual environment not found. Run the installation steps from README.md first."
}
if (-not (Test-Path -LiteralPath $ollama)) {
    throw "Ollama portable executable not found at $ollama."
}

$ollamaHealth = Invoke-WebRequest -Uri "http://127.0.0.1:11434/api/version" -UseBasicParsing -TimeoutSec 2 -ErrorAction SilentlyContinue
if (-not $ollamaHealth) {
    Start-Process -FilePath $ollama -ArgumentList "serve" -WindowStyle Hidden
    Start-Sleep -Seconds 3
}

$apiHealth = Invoke-WebRequest -Uri "http://127.0.0.1:8000/api/health" -UseBasicParsing -TimeoutSec 2 -ErrorAction SilentlyContinue
if (-not $apiHealth) {
    Start-Process -FilePath $python -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000" -WorkingDirectory $projectRoot -WindowStyle Hidden
}

$uiHealth = Invoke-WebRequest -Uri "http://127.0.0.1:8501/_stcore/health" -UseBasicParsing -TimeoutSec 2 -ErrorAction SilentlyContinue
if (-not $uiHealth) {
    Start-Process -FilePath $python -ArgumentList "-m", "streamlit", "run", "frontend\Home.py", "--server.address=127.0.0.1", "--server.port=8501", "--server.headless=true" -WorkingDirectory $projectRoot -WindowStyle Hidden
}

Start-Sleep -Seconds 4
Start-Process "http://127.0.0.1:8501"
Write-Host "DocuMind AI is running at http://127.0.0.1:8501"
