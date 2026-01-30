@echo off
echo Aplikacioni Trupi dhe Shendeti...
echo.

REM Activate virtual environment
call venv\Scripts\activate

REM Run the Flask app
python app.py

pause