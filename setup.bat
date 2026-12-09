@echo off
python -m venv .venv
call .venv\Scriptsctivate
pip install -r requirements.txt
if not exist .env copy .env.example .env
echo Done. Open .env and paste your GEMINI_API_KEY, then run run.bat
