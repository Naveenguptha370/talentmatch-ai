$ErrorActionPreference = "Stop"
Set-Location "$PSScriptRoot\..\backend"
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
