#!/bin/bash

# HubSpot Contact Manager Run Script
echo "🚀 Starting HubSpot Contact Manager..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run ./setup.sh first."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if .env is configured
if grep -q "your_hubspot_token_here" .env; then
    echo "❌ Please configure your .env file with actual tokens first!"
    echo "Update these values in .env:"
    echo "- HUBSPOT_ACCESS_TOKEN"
    echo "- NGROK_AUTHTOKEN"
    exit 1
fi

echo "🔧 Environment configured, starting FastAPI server..."
echo "📱 Web Interface: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo "🔗 Webhook Test: http://localhost:8000/webhook/test"
echo ""
echo "💡 In another terminal, run: ngrok http 8000"
echo ""

# Start the FastAPI application
uvicorn main:app --reload --host 0.0.0.0 --port 8000
