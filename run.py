#!/usr/bin/env python3
"""
Quick start script for Research Assistant Web Application

This script provides a convenient way to launch the web application
with proper error handling and startup checks.
"""

import sys
import os


def check_dependencies():
    """Check if required dependencies are installed"""
    required = [
        'flask',
        'langchain',
        'langgraph',
        'chromadb',
        'pypdf',
        'langchain_groq'
    ]

    missing = []
    for package in required:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing.append(package)

    if missing:
        print("[ERROR] Missing required packages:")
        for pkg in missing:
            print(f"   - {pkg}")
        print("\nInstall dependencies with:")
        print("   pip install -r requirements.txt")
        sys.exit(1)


def check_config():
    """Check if configuration is set up"""
    try:
        from config import GROQ_API_KEY
        if not GROQ_API_KEY or GROQ_API_KEY == "your_api_key_here":
            print("[WARNING] Groq API key not configured")
            print("   Edit config.py and add your API key")
            response = input("\n   Continue anyway? (y/n): ")
            if response.lower() != 'y':
                sys.exit(1)
    except ImportError:
        print("[ERROR] Configuration file not found")
        print("   Ensure config.py exists in the project directory")
        sys.exit(1)


def create_directories():
    """Create necessary directories"""
    dirs = ['uploads', 'chroma_research_db', 'static/css', 'static/js', 'templates']
    for directory in dirs:
        os.makedirs(directory, exist_ok=True)


def main():
    """Main startup function"""
    print("=" * 60)
    print("Research Assistant AI - Web Application")
    print("=" * 60)
    print()

    print("Running startup checks...")
    check_dependencies()
    print("   [OK] All dependencies installed")

    check_config()
    print("   [OK] Configuration valid")

    create_directories()
    print("   [OK] Directories created")

    print()
    print("Starting web server...")
    print("=" * 60)
    print()

    # Import and run Flask app
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n\nShutting down gracefully...")
        print("   Thank you for using Research Assistant AI!")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Error starting application: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()