@echo off
echo Starting Backend with Virtual Environment

REM Activate the virtual environment
echo Activating virtual environment...
call newenv\Scripts\activate.bat

REM Check if activation worked
if not defined VIRTUAL_ENV (
  echo Failed to activate virtual environment.
  echo Make sure newenv exists and is properly set up.
  pause
  exit /b 1
)

REM Start the FastAPI server
echo Starting FastAPI server...
uvicorn app.main:app --reload

pause
