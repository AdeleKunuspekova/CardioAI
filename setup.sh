#!/bin/bash

# Setup script for Cardiology AI Agent
# Installs dependencies and sets up the project

set -e

echo "🏥 Setting up Cardiology AI Agent..."

# Check Python version
echo "📋 Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed!"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✅ Python $PYTHON_VERSION found"

# Check Node.js version
echo "📋 Checking Node.js version..."
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed!"
    exit 1
fi

NODE_VERSION=$(node --version)
echo "✅ Node.js $NODE_VERSION found"

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
    echo "⚠️  Please edit .env and add your OpenAI API key!"
fi

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r backend/requirements.txt

# Install Node dependencies
echo "📦 Installing Node.js dependencies..."
cd frontend
npm install
cd ..

# Check if data file exists
if [ ! -f "all_years_data.xlsx" ]; then
    echo "⚠️  Warning: all_years_data.xlsx not found!"
    echo "   You'll need this file to train the ML models."
    echo "   Place it in the project root directory."
fi

# Train models if data exists
if [ -f "all_years_data.xlsx" ]; then
    echo "🤖 Training ML models..."
    python train.py
    echo "✅ Models trained successfully!"
else
    echo "⏭️  Skipping model training (no data file)"
fi

echo "
✅ Setup complete!

Next steps:
1. Edit .env and add your OpenAI API key
2. If you haven't already, place all_years_data.xlsx in the project root
3. Run './start.sh' to start the application

For manual start:
  Backend:  uvicorn backend.app.main:app --reload --port 8000
  Frontend: cd frontend && npm run dev
"

# Make start script executable
chmod +x start.sh

echo "🎉 Ready to go! Run './start.sh' to start the application."