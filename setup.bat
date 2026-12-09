@echo off
python -m venv .venv
call .venv\Scripts\activate
pip install -r requirements.txt
if not exist .env copy .env.example .env
echo.
echo Done. Open .env and paste your GEMINI_API_KEY, then run run.bat
pause
