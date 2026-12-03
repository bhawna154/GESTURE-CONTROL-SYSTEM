#!/bin/bash

# Surgical Touchless Gesture Control System - Run Script
# Easy way to start the complete system

echo "========================================================"
echo "   SURGICAL TOUCHLESS GESTURE CONTROL SYSTEM"
echo "========================================================"
echo ""

# Check if we're in the right directory
if [ ! -f "backend/app.py" ]; then
    echo "❌ ERROR: Please run this script from surgical_system directory"
    echo "Current directory: $(pwd)"
    echo "Expected: /Users/bhdevi2601/co op/surgical_system"
    exit 1
fi

# Check Python installation
echo "🔍 Checking Python installation..."
python3 --version
if [ $? -ne 0 ]; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check dependencies
echo "🔍 Checking dependencies..."
if ! python3 -c "import flask" 2>/dev/null; then
    echo "⚠️ Flask not found. Installing dependencies..."
    pip3 install --break-system-packages flask flask-cors
fi

if ! python3 -c "import cv2" 2>/dev/null; then
    echo "⚠️ OpenCV not found. Installing..."
    pip3 install --break-system-packages opencv-python numpy
fi

echo "✅ Dependencies check complete"

# Create necessary directories
echo "📁 Creating required directories..."
mkdir -p medical_images logs

# Start the backend server
echo ""
echo "🚀 Starting Surgical System Backend..."
echo "========================================================"
echo "📊 System will be available at: http://localhost:5000"
echo "📱 Open this URL in your web browser"
echo ""
echo "📋 Available API Endpoints:"
echo "   • GET  /api/patients          - Get all patients"
echo "   • GET  /api/patient/<id>      - Get patient details"
echo "   • POST /api/gesture           - Process gesture"
echo "   • POST /api/image/transform   - Transform image"
echo "   • GET  /api/system/status     - Get system status"
echo "========================================================"
echo ""
echo "💡 Press Ctrl+C to stop the server"
echo ""

# Change to backend directory and start server
cd backend
python3 app.py

# After server stops
echo ""
echo "========================================================"
echo "   SYSTEM SHUTDOWN COMPLETE"
echo "========================================================"
echo "Thank you for using the Surgical Touchless Gesture Control System"