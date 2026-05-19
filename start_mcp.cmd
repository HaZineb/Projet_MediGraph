@echo off
cd /d "%~dp0"
set UV_CACHE_DIR=%~dp0.uv-cache
uv run python mcp_server\server.py
