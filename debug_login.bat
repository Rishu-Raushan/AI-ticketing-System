@echo off
echo ==========================================================
echo       FRONTEND LOGIN DIAGNOSTIC TOOL
echo ==========================================================
echo.
echo This tool helps diagnose issues with the frontend login.
echo.

REM Check if backend is running
echo Checking if backend is running...
powershell -Command "if ((Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue).Count -eq 0) { Write-Host 'PROBLEM: Backend is not running!' } else { Write-Host 'SUCCESS: Backend is running on port 8000' }"

echo.
echo Testing login API directly with admin credentials...
echo.
powershell -Command "$body = @{username='admin';password='admin123'}; try { $result = Invoke-RestMethod -Uri 'http://localhost:8000/auth/login' -Method 'POST' -Body $body -ContentType 'application/x-www-form-urlencoded'; Write-Host 'SUCCESS: Login API works with admin!' } catch { Write-Host 'PROBLEM: Login API failed with admin credentials!' }"

echo.
echo Testing login API with your actual credentials...
echo.
powershell -Command "$body = @{username='rishuraushan';password='rishu1234'}; try { $result = Invoke-RestMethod -Uri 'http://localhost:8000/auth/login' -Method 'POST' -Body $body -ContentType 'application/x-www-form-urlencoded'; Write-Host 'SUCCESS: Login API works with your credentials!' } catch { Write-Host 'PROBLEM: Login API failed with your credentials!' }"

echo.
echo ==========================================================
echo NEXT STEPS:
echo ==========================================================
echo.
echo 1. Clear browser cache and localStorage:
echo    - Open browser DevTools (F12)
echo    - Go to Application tab
echo    - Select Storage > Local Storage > http://localhost:3000
echo    - Click "Clear All"
echo.
echo 2. Try logging in with your working credentials
echo.
echo 3. Check browser console (F12 > Console) for detailed logs
echo.
echo ==========================================================

pause
