@echo off
cd /d "%~dp0"
chcp 65001 >nul
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -X utf8 app.py --no-browser
) else (
  python -X utf8 app.py --no-browser
)
pause
