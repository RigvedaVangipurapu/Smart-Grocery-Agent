#!/bin/bash
# Smart Grocery Assistant - Startup Script
# ========================================

echo "🧠 Smart Grocery Memory Agent"
echo "=============================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "   Please create a .env file with your GEMINI_API_KEY"
    echo "   Example: GEMINI_API_KEY=your_api_key_here"
    echo ""
fi

# Check if GEMINI_API_KEY is set
if [ -z "$GEMINI_API_KEY" ] && [ ! -f .env ]; then
    echo "❌ GEMINI_API_KEY not found!"
    echo "   Please set your API key either:"
    echo "   1. Create a .env file with GEMINI_API_KEY=your_key"
    echo "   2. Or run: export GEMINI_API_KEY=your_key"
    echo ""
    exit 1
fi

echo "✅ Starting Smart Grocery Assistant..."
echo ""

# Run the application
streamlit run main.py

# Alternative: Use python main.py if you prefer
# python main.py
