#!/bin/bash

# FivMint AI - Production Startup Script

echo "======================================"
echo "  FivMint AI - Prediction-as-a-Service"
echo "======================================"

# Navigate to backend
cd backend

# Install dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt -q

# Start the API server
echo "Starting API server on http://localhost:8000..."
echo "API Documentation: http://localhost:8000/docs"
echo ""
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
