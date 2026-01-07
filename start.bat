@echo off
echo ==========================================
echo Starting Scraper Pro Servers
echo ==========================================

start "Scraper Backend" cmd /k "cd backend && python main.py"
start "Scraper Frontend" cmd /k "cd frontend && python -m http.server 3000"

echo Servers are being started:
echo Backend: http://localhost:8080
echo Frontend: http://localhost:3000
echo ==========================================
timeout /t 3 /nobreak > nul
start http://localhost:3000
pause
