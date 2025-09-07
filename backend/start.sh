#!/bin/bash

# FRA Atlas & WebGIS DSS Backend Startup Script

echo "🚀 Starting FRA Atlas & WebGIS DSS Backend..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Copying from .env.example..."
    cp .env.example .env
    echo "📝 Please edit .env file with your configuration before running again."
    exit 1
fi

# Create necessary directories
mkdir -p uploads models logs

# Check if running in Docker
if [ -f /.dockerenv ]; then
    echo "🐳 Running in Docker container..."
    uvicorn main:app --host 0.0.0.0 --port 8000
else
    echo "💻 Running locally..."
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        echo "📦 Creating virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    echo "🔧 Activating virtual environment..."
    source venv/bin/activate
    
    # Install dependencies
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt
    
    # Run the application
    echo "🏃 Starting FastAPI server..."
    uvicorn main:app --host 0.0.0.0 --port 8000 --reload
fi