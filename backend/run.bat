@echo off
REM Script to run the FastAPI backend on Windows

echo Starting Resume AI Backend...
echo Make sure you have:
echo 1. Created virtual environment (python -m venv venv)
echo 2. Activated it (venv\Scripts\activate)
echo 3. Installed dependencies (pip install -r requirements.txt)
echo 4. Created .env file with API keys
echo.
python main.py
pause
