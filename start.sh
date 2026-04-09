#!/bin/bash

# Startup script for Cardiology AI Agent
# Runs both backend and frontend concurrently

set -e

echo "🏥 Starting Cardiology AI Agent..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    echo "Please create .env with your OPENAI_API_KEY"
    exit 1
fi

# Check if models are trained
if [ ! -d "models/phenotype" ] || [ ! -d "models/hypertensia" ]; then
    echo "⚠️  Warning: ML models not found!"
    echo "Run 'python train.py' first to train models"
    exit 1
fi

# Function to cleanup on exit
cleanup() {
    echo "
🛑 Stopping services..."
    kill 0
}

trap cleanup EXIT

# Start backend
echo "🚀 Starting Backend (FastAPI) on port 8000..."
cd "$(dirname "$0")"
uvicorn backend.app.main:app --reload --port 8000 &
BACKEND_PID=$!

# Wait for backend to start
echo "⏳ Waiting for backend to initialize..."
sleep 3

# Start frontend
echo "🚀 Starting Frontend (Vite) on port 5173..."
cd frontend
npm run dev &
FRONTEND_PID=$!

echo "
✅ Services started successfully!

📊 Backend:  http://localhost:8000
📚 API Docs: http://localhost:8000/docs
🎨 Frontend: http://localhost:5173

Press Ctrl+C to stop all services
"

# Wait for processes
wait