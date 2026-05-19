@echo off
cd /d "%~dp0backend"
set UV_CACHE_DIR=%~dp0.uv-cache
uv run langgraph dev --config langgraph.json
