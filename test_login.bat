@echo off
echo Testing Login Flow...

REM Ensure the backend is running
echo Checking if backend is running on port 8000...
powershell -Command "if ((Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue).Count -eq 0) { Write-Host 'Backend not running! Starting it now...'; Start-Process cmd -ArgumentList '/c cd %~dp0 && newenv\Scripts\activate && uvicorn app.main:app --reload' } else { Write-Host 'Backend is running.' }"

REM Wait for backend to be ready
echo Waiting for backend to be ready...
timeout /t 5 /nobreak > nul

REM Run a test login API call directly
echo Testing login API...
powershell -Command "Invoke-WebRequest -Method POST -Uri 'http://localhost:8000/auth/login' -ContentType 'application/x-www-form-urlencoded' -Body 'username=ashish&password=Password123' -UseBasicParsing | Select-Object -ExpandProperty Content | ConvertFrom-Json | Format-List"

echo.
echo Testing complete. Check the output above for any errors.
echo.
echo If login works from curl but not from the frontend, the issue might be with CORS or the frontend code.
echo.
pause
