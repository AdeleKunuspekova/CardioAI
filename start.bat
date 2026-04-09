@echo off
REM Startup script for Cardiology AI Agent (Windows)
REM Runs both backend and frontend concurrently

echo Starting Cardiology AI Agent...

REM Check if .env exists
if not exist .env (
    echo Error: .env file not found!
    echo Please create .env with your OPENAI_API_KEY
    pause
    exit /b 1
)

REM Check if models are trained
if not exist models\phenotype (
    echo Warning: ML models not found!
    echo Run 'python train.py' first to train models
    pause
    exit /b 1
)

REM Start backend in new window
echo Starting Backend (FastAPI) on port 8000...
start "Backend" cmd /k "uvicorn backend.app.main:app --reload --port 8000"

REM Wait for backend
timeout /t 3 /nobreak >nul

REM Start frontend in new window
echo Starting Frontend (Vite) on port 5173...
start "Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo Services started successfully!
echo.
echo Backend:  http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo Frontend: http://localhost:5173
echo.
echo Close the command windows to stop services
pause