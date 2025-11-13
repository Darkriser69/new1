#!/bin/bash

# Forensic Extractor Web UI Startup Script

echo "🔍 Forensic Extractor Web UI Startup Script"
echo "=========================================="

# Check if we're in the right directory
if [ ! -f "frontend/app.py" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    echo "   Expected to find: frontend/app.py"
    exit 1
fi

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python3 is not installed or not in PATH"
    exit 1
fi

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ Error: pip3 is not installed or not in PATH"
    exit 1
fi

echo "✅ Python3 and pip3 are available"

# Backend setup
echo "🔧 Setting up backend..."
cd backend

# Check if backend virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating backend virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Error: Failed to create backend virtual environment"
        exit 1
    fi
fi

# Activate backend virtual environment and install dependencies
echo "🔧 Activating backend virtual environment and installing dependencies..."
source venv/bin/activate
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ Error: Failed to install backend dependencies"
    exit 1
fi
deactivate
cd ..
echo "✅ Backend setup complete"


# Navigate to frontend directory
cd frontend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Error: Failed to create virtual environment"
        exit 1
    fi
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "📥 Installing Python dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Error: Failed to install dependencies"
    exit 1
fi

echo "✅ Dependencies installed successfully"

# Check if backend output directory exists
if [ ! -d "../output" ]; then
    echo "📁 Creating output directory..."
    mkdir -p ../output
fi

# Check if there are any existing cases
case_count=$(find ../output -maxdepth 1 -type d | wc -l)
case_count=$((case_count - 1))  # Subtract 1 for the output directory itself

if [ $case_count -eq 0 ]; then
    echo "⚠️  No forensic cases found in ../output/"
    echo "   You can run an extraction from the web interface or use the backend directly"
    echo "   Example: cd ../backend && python3 forensic_extractor_v3.py --image fake_forensic_image.dd --output ../output --case-id test_case"
fi

echo ""
echo "🚀 Starting Forensic Extractor Web UI..."
echo "   URL: http://localhost:5000"
echo "   Press Ctrl+C to stop the server"
echo ""

# Start the Flask application
python app.py