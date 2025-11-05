@echo off
echo ====================================
echo  CEREBULB AI Chatbot Studio Setup
echo  Created by Shivam Jayswal
echo ====================================
echo.

REM Check if .env exists
if not exist .env (
    echo Creating .env file from template...
    copy .env.example .env
    echo.
    echo IMPORTANT: Please edit .env and add your API keys!
    echo Press any key after you've added your GROQ_API_KEY...
    pause
)

REM Create virtual environment if it doesn't exist
if not exist venv (
    echo Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment and install dependencies
echo Installing Python dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt

REM Create data directories
if not exist data\uploads mkdir data\uploads
if not exist data\vector_stores mkdir data\vector_stores
if not exist data\knowledge_bases mkdir data\knowledge_bases

REM Initialize database
echo Initializing database...
python -c "from database import init_db; init_db()"

echo.
echo ====================================
echo  Setup Complete!
echo ====================================
echo.
echo Backend will run on: http://localhost:8000
echo Frontend will run on: http://localhost:3000
echo.
echo To start:
echo 1. Backend: python main.py
echo 2. Frontend: cd frontend ^&^& npm install ^&^& npm run dev
echo.
echo For Docker: docker-compose up -d
echo.
pause
