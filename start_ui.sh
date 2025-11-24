#!/bin/bash

# Convenience script to run the Streamlit UI with proper virtual environment

echo "🚀 Starting Data Analysis Agentic System Web UI..."
echo "📁 Working directory: $(pwd)"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup first."
    exit 1
fi

# Check if required files exist
if [ ! -f "ui/app.py" ]; then
    echo "❌ UI app not found. Make sure you're in the project directory."
    exit 1
fi

echo "🔧 Using virtual environment Python..."
PYTHON_PATH="$(pwd)/venv/bin/python3.12"

if [ ! -f "$PYTHON_PATH" ]; then
    echo "❌ Python not found in virtual environment."
    exit 1
fi

echo "🌐 Starting Streamlit server..."
echo "📊 Web UI will be available at: http://localhost:8501"

# Run Streamlit with full paths to avoid issues
"$PYTHON_PATH" -m streamlit run "$(pwd)/ui/app.py"
