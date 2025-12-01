#!/bin/bash
# Startup script for Natural Language Database Query Application

echo "🚀 Starting Natural Language Database Query Application"
echo "=================================================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed or not in PATH"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/pyvenv.cfg" ] || [ ! -d "venv/lib" ]; then
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from template..."
    if [ -f "env.example" ]; then
        cp env.example .env
        echo "✅ Created .env file. Please edit it and add your OpenAI API key."
    else
        echo "❌ env.example file not found"
        exit 1
    fi
fi

# Setup database if needed
if [ ! -f "nl_query.db" ]; then
    echo "🗄️  Setting up database..."
    python setup_database.py
fi

# Start the application
echo "🌟 Starting FastAPI server..."
echo "   Open http://localhost:8000 in your browser"
echo "   Press Ctrl+C to stop the server"
echo ""

python3 -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
