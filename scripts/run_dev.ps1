$ErrorActionPreference = "Stop"
if (-not (Test-Path ".venv")) { python -m venv .venv }
& .venv\Scripts\python.exe -m pip install -r requirements.txt
Write-Host "Start the API in this terminal:"
Write-Host "  .venv\Scripts\python.exe -m uvicorn app.main:app --reload"
Write-Host "Then start the UI in a second terminal:"
Write-Host "  .venv\Scripts\python.exe -m streamlit run frontend/Home.py"
