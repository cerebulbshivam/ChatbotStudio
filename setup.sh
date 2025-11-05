#!/bin/bash

echo "===================================="
echo " CEREBULB AI Chatbot Studio Setup"
echo " Created by Shivam Jayswal"
echo "===================================="
echo

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo
    echo "IMPORTANT: Please edit .env and add your API keys!"
    echo "Press Enter after you've added your GROQ_API_KEY..."
    read
fi

# Create virtual environment if it doesn't exist
if [ ! -d venv ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment and install dependencies
echo "Installing Python dependencies..."
source venv/bin/activate
pip install -r requirements.txt

# Create data directories
mkdir -p data/uploads
mkdir -p data/vector_stores
mkdir -p data/knowledge_bases

# Initialize database
echo "Initializing database..."
python -c "from database import init_db; init_db()"

echo
echo "===================================="
echo " Setup Complete!"
echo "===================================="
echo
echo "Backend will run on: http://localhost:8000"
echo "Frontend will run on: http://localhost:3000"
echo
echo "To start:"
echo "1. Backend: python main.py"
echo "2. Frontend: cd frontend && npm install && npm run dev"
echo
echo "For Docker: docker-compose up -d"
echo
