#!/bin/bash

echo "========================================"
echo "  Starting NeuroMesh Dashboard"
echo "========================================"
echo ""

# Start Flask backend in background
echo "Starting Flask API backend..."
cd backend
python3 api.py &
BACKEND_PID=$!
cd ..

# Wait for backend to start
sleep 3

# Start React frontend
echo ""
echo "Starting React frontend..."
cd frontend
npm start &
FRONTEND_PID=$!
cd ..

echo ""
echo "========================================"
echo "  NeuroMesh is running!"
echo "========================================"
echo ""
echo "Backend API: http://localhost:5000"
echo "Frontend:    http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for user interrupt
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait

