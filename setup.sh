#!/bin/bash

# HubSpot Contact Manager Setup Script
echo "🚀 Setting up HubSpot Contact Manager..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check if .env file needs configuration
if grep -q "your_hubspot_token_here" .env; then
    echo ""
    echo "⚠️  CONFIGURATION REQUIRED:"
    echo "Please update the .env file with your actual tokens:"
    echo "- HUBSPOT_ACCESS_TOKEN (from HubSpot Private App)"
    echo "- HUBSPOT_WEBHOOK_SECRET (optional)"
    echo "- NGROK_AUTHTOKEN (from ngrok dashboard)"
    echo ""
    echo "After updating .env, run: ./run.sh"
else
    echo "✅ Setup complete! Run ./run.sh to start the application."
fi
