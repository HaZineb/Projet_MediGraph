@echo off
cd /d "%~dp0"
set UV_CACHE_DIR=%~dp0.uv-cache
uv run uvicorn backend.app.api:app --reload --host 127.0.0.1 --port 8000
