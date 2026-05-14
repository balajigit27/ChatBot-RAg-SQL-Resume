#!/usr/bin/env python3
"""
Startup script for the chatbot platform

This script handles:
1. Environment setup
2. Database initialization
3. Vector store setup
4. Application startup
"""

import os
import sys
import subprocess
from pathlib import Path

def print_banner():
    """Print startup banner"""
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║     LLM-Powered Chatbot Platform - Startup Script         ║
    ║     Enterprise-grade RAG + SQL Conversational AI           ║
    ╚═══════════════════════════════════════════════════════════╝
    """)


def check_environment():
    """Check if all required environment variables are set"""
    print("✓ Checking environment variables...")
    
    required_vars = [
        "OPENAI_API_KEY",
        "DATABASE_URL",
        "SECRET_KEY",
    ]
    
    missing = []
    for var in required_vars:
        if not os.getenv(var):
            missing.append(var)
    
    if missing:
        print(f"✗ Missing required environment variables: {', '.join(missing)}")
        print("  Please set them in your .env file")
        return False
    
    print("✓ All required environment variables are set")
    return True


def check_dependencies():
    """Check if all dependencies are installed"""
    print("\n✓ Checking Python dependencies...")
    
    try:
        import fastapi
        import sqlalchemy
        import langchain
        import openai
        print("✓ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("  Run: pip install -r requirements.txt")
        return False


def init_database():
    """Initialize database"""
    print("\n✓ Initializing database...")
    
    try:
        from backend.app.db.init_db import init_db
        init_db()
        print("✓ Database initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        return False


def create_upload_directory():
    """Create upload directory if it doesn't exist"""
    print("\n✓ Setting up directories...")
    
    upload_dir = "data/documents"
    logs_dir = "logs"
    
    Path(upload_dir).mkdir(parents=True, exist_ok=True)
    Path(logs_dir).mkdir(parents=True, exist_ok=True)
    
    print(f"✓ Created directories: {upload_dir}, {logs_dir}")


def start_application():
    """Start the FastAPI application"""
    print("\n✓ Starting FastAPI application...")
    print("  Server running at: http://localhost:8000")
    print("  API Documentation: http://localhost:8000/docs")
    print("  ReDoc Documentation: http://localhost:8000/redoc")
    print("\n  Press Ctrl+C to stop the server\n")
    
    try:
        subprocess.run([
            "uvicorn",
            "app.main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ], cwd="backend")
    except KeyboardInterrupt:
        print("\n✓ Application stopped")


def main():
    """Main startup routine"""
    print_banner()
    
    # Change to script directory
    script_dir = Path(__file__).parent.absolute()
    os.chdir(script_dir)
    
    # Run checks
    if not check_environment():
        sys.exit(1)
    
    if not check_dependencies():
        sys.exit(1)
    
    # Initialize
    create_upload_directory()
    if not init_database():
        sys.exit(1)
    
    # Start application
    start_application()


if __name__ == "__main__":
    main()
