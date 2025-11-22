#!/bin/bash
# Quick start script for Dota 2 Rank Checker

set -e

echo "🎮 Dota 2 Rank Checker - Quick Start"
echo "===================================="
echo ""

# Check if Poetry is installed
if ! command -v poetry &> /dev/null; then
    echo "❌ Poetry is not installed!"
    echo "📦 Install Poetry first:"
    echo "   curl -sSL https://install.python-poetry.org | python3 -"
    echo ""
    echo "Or visit: https://python-poetry.org/docs/#installation"
    exit 1
fi

echo "✓ Poetry found"

# Check if dependencies are installed
if [ ! -d ".venv" ] && [ ! -f "poetry.lock" ]; then
    echo "📦 Installing dependencies..."
    poetry install
    echo "✓ Dependencies installed"
else
    echo "✓ Dependencies already installed"
fi

echo ""
echo "🚀 Starting Streamlit app..."
echo "   App will open at: http://localhost:8501"
echo ""
echo "   Press Ctrl+C to stop"
echo "===================================="
echo ""

# Run the app
poetry run streamlit run streamlit_app.py
