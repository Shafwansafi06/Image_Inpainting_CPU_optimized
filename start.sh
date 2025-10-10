#!/bin/bash

# RePaintAI Startup Script
# This script starts both backend and frontend services

echo "🎨 Starting RePaintAI..."
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${YELLOW}⚠ Python 3 is not installed. Please install Python 3.11+${NC}"
    exit 1
fi

# Check if Node is installed
if ! command -v node &> /dev/null; then
    echo -e "${YELLOW}⚠ Node.js is not installed. Please install Node.js 18+${NC}"
    exit 1
fi

# Start Backend
echo -e "${BLUE}📦 Starting Backend...${NC}"
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Install dependencies if needed
if [ ! -f ".venv/installed" ]; then
    echo "Installing Python dependencies..."
    pip install -r app/requirements.txt
    touch .venv/installed
fi

# Start backend in background
echo -e "${GREEN}✓ Starting FastAPI server on port 8000...${NC}"
uvicorn app.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

cd ..

# Start Frontend
echo -e "${BLUE}📦 Starting Frontend...${NC}"
cd frontend

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "Installing Node dependencies..."
    npm install
fi

# Start frontend in background
echo -e "${GREEN}✓ Starting Vite dev server on port 5173...${NC}"
npm run dev &
FRONTEND_PID=$!

cd ..

# Wait a bit for servers to start
sleep 3

echo ""
echo -e "${GREEN}✨ RePaintAI is running!${NC}"
echo ""
echo -e "Backend API:  ${BLUE}http://localhost:8000${NC}"
echo -e "Frontend App: ${BLUE}http://localhost:5173${NC}"
echo -e "API Docs:     ${BLUE}http://localhost:8000/docs${NC}"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}Stopping services...${NC}"
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo -e "${GREEN}✓ Services stopped${NC}"
    exit 0
}

# Trap Ctrl+C
trap cleanup INT

# Wait for processes
wait
