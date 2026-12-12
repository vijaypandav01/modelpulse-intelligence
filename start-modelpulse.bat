@echo off
REM ModelPulse Intelligence one-click launcher
REM Starts the FastAPI backend on 8001 and the Vite frontend on 5173.

echo Starting ModelPulse Intelligence...
start "ModelPulse Backend" cmd /k "cd /d "%~dp0backend" && set PYTHONPATH=%CD% && python -m uvicorn app.main:app --host 127.0.0.1 --port 8001"
start "ModelPulse Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo Waiting for servers to boot...
timeout /t 6 /nobreak >nul

echo Opening http://localhost:5173
start "" "http://localhost:5173"
