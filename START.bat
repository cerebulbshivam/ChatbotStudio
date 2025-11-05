@echo off
title CEREBULB AI Chatbot Studio - Quick Start
color 0B

echo.
echo ========================================
echo   CEREBULB AI Chatbot Studio
echo   Created by Shivam Jayswal
echo ========================================
echo.

:menu
echo Choose an option:
echo.
echo [1] Run Backend (FastAPI)
echo [2] Run Frontend (Next.js)
echo [3] Run Both (Backend + Frontend)
echo [4] Setup Environment
echo [5] Docker Compose (Full Stack)
echo [0] Exit
echo.
set /p choice="Enter your choice: "

if "%choice%"=="1" goto backend
if "%choice%"=="2" goto frontend
if "%choice%"=="3" goto both
if "%choice%"=="4" goto setup
if "%choice%"=="5" goto docker
if "%choice%"=="0" goto end
goto menu

:backend
echo.
echo Starting Backend...
call venv\Scripts\activate.bat
python main.py
goto end

:frontend
echo.
echo Starting Frontend...
cd frontend
npm run dev
goto end

:both
echo.
echo Starting Backend...
start "CEREBULB Backend" cmd /k "venv\Scripts\activate.bat && python main.py"
timeout /t 3
echo.
echo Starting Frontend...
start "CEREBULB Frontend" cmd /k "cd frontend && npm run dev"
echo.
echo Both services started!
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
goto end

:setup
echo.
echo Running setup...
call setup-windows.bat
goto menu

:docker
echo.
echo Starting with Docker Compose...
docker-compose up -d
echo.
echo Services started!
echo Frontend: http://localhost:3000
echo Backend API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
goto end

:end
echo.
pause
