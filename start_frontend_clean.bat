@echo off
echo Running Frontend with Clean Environment

REM Stop any running React processes
echo Stopping any existing React processes...
taskkill /f /im node.exe /fi "WINDOWTITLE eq react-scripts*" 2>nul
if errorlevel 1 echo No React processes found

REM Clear localStorage in Chrome (if this is the browser you use)
echo Clearing browser data for localhost (Chrome)...
echo This step is manual: Please open Chrome DevTools and run:
echo     localStorage.clear()
echo in the console tab before testing.
pause

REM Start the frontend
echo Starting React frontend...
cd frontend
start cmd /k "echo Starting React app... && npm start"

echo.
echo Instructions:
echo 1. Wait for the React app to start in your browser
echo 2. Try to login with your credentials
echo 3. Check the browser console (F12) for detailed debug logs
echo 4. If login still fails, check if the backend is running
echo.
echo To start the backend again, run: test_backend.bat
echo.
pause
