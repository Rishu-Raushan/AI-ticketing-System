@echo off
echo Starting AI Ticket System Test...
echo.
echo Starting Backend Server...
start cmd /c "cd %~dp0 && newenv\Scripts\activate && uvicorn app.main:app --reload"
echo.
echo Waiting for backend to initialize (5 seconds)...
timeout /t 5 /nobreak > nul
echo.
echo Starting Frontend...
start cmd /c "cd %~dp0\frontend && npm start"
echo.
echo Both applications should now be running.
echo - Backend running on http://localhost:8000
echo - Frontend will open automatically in your browser
echo.
echo Press any key to exit this window...
pause > nul
