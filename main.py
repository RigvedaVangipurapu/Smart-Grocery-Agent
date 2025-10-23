#!/usr/bin/env python3
"""
Smart Grocery Memory Agent - Main Application
=============================================
Multi-agent grocery assistant with natural language understanding.
"""

import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# Set default environment variables if not already set
if not os.getenv('DATABASE_PATH'):
    os.environ['DATABASE_PATH'] = './database/grocery_agent.db'
if not os.getenv('DEBUG'):
    os.environ['DEBUG'] = 'True'
if not os.getenv('LOG_LEVEL'):
    os.environ['LOG_LEVEL'] = 'INFO'

def main():
    """Main application entry point."""
    print("🧠 Smart Grocery Memory Agent")
    print("=" * 40)
    print("Starting application...")
    
    # Import and run Streamlit app
    try:
        import streamlit as st
        from frontend.app import run_app
        run_app()
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install requirements: pip install -r requirements.txt")
        return 1
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
