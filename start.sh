#!/bin/bash

# LMP - Line Maintenance Planning System
# Startup script for local development

set -e

echo "================================"
echo "LMP - Line Maintenance Planning"
echo "================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if directories exist
if [ ! -d "frontend" ] || [ ! -d "backend" ]; then
    echo -e "${RED}Error: frontend and backend directories not found${NC}"
    exit 1
fi

# Create logs directory
mkdir -p logs
mkdir -p backend/uploads

echo -e "${YELLOW}Starting Backend...${NC}"

# Start Backend
cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate || . venv/Scripts/activate

# Install/update dependencies
echo "Installing backend dependencies..."
pip install -r requirements.txt > /dev/null 2>&1

# Start Flask server in background
echo -e "${GREEN}✓ Backend starting on http://localhost:8000${NC}"
python app.py &
BACKEND_PID=$!

cd ..

# Small delay to ensure backend is ready
sleep 2

echo ""
echo -e "${YELLOW}Starting Frontend...${NC}"

# Start Frontend
cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install > /dev/null 2>&1
fi

echo -e "${GREEN}✓ Frontend starting on http://localhost:5173${NC}"
npm run dev &
FRONTEND_PID=$!

cd ..

echo ""
echo "================================"
echo -e "${GREEN}✓ LMP is ready!${NC}"
echo "================================"
echo ""
echo "Frontend:  http://localhost:5173"
echo "Backend:   http://localhost:8000"
echo "API Docs:  http://localhost:8000/api"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop both services${NC}"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}Stopping services...${NC}"
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    echo -e "${GREEN}✓ Services stopped${NC}"
}

# Trap Ctrl+C
trap cleanup INT

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID
