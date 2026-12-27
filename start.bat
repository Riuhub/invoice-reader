@echo off
cd /d "%~dp0"
call .venv\Scripts\activate
set GEMINI_MODEL=gemini-3.5-flash-lite
start "" cmd /c "timeout /t 4 >nul && start http://localhost:8000"
uvicorn main:app