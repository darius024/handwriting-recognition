@echo off
REM Start the Handwriting Recognition API server on Windows
echo ============================================================
echo   HANDWRITING RECOGNITION - ML BACKEND SERVER
echo ============================================================
echo.

REM Check if venv exists
if exist venv\Scripts\activate.bat (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo Warning: Virtual environment not found. 
    echo Run: python -m venv venv ^&^& venv\Scripts\activate ^&^& pip install -r requirements.txt
    echo.
)

echo Starting API server on http://localhost:5000
echo Press Ctrl+C to stop.
echo.

cd src
python api.py --port 5000

pause
