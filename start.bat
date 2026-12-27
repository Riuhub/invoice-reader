@echo off
cd /d "%~dp0"
call .venv\Scripts\activate
set GEMINI_MODEL=gemini-3.5-flash-lite
python desktop.py
if errorlevel 1 pause