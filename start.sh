#!/bin/bash

echo "Resume & Job Match Agent - Quick Start"
echo "====================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt
echo ""

# Check for .env file
if [ ! -f ".env" ]; then
    echo "WARNING: No .env file found!"
    echo "Please copy .env.example to .env and add your API keys."
    echo ""
    exit 1
fi

# Start the server
echo "Starting the server..."
echo ""
echo "Access the application at: http://localhost:8000"
echo "API documentation at: http://localhost:8000/docs"
echo ""
python -m uvicorn backend.api.main:app --reload --port 8000
