#!/usr/bin/env python3
"""
Production Startup Script
Initializes database and starts the Flask application for production
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv('config.env')

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def start_production():
    """Start production application with database initialization"""
    print("Starting Arki AI Production Server...")
    
    # Setup Railway environment first
    try:
        from railway_config import setup_railway_environment
        setup_railway_environment()
    except Exception as e:
        print(f"Railway config error: {e}")
    
    # Initialize database first
    try:
        from force_production_db_update import force_update_production_database
        force_update_production_database()
    except Exception as e:
        print(f"Database initialization error: {e}")
        # Try fallback initialization
        try:
            from init_production_db import init_production_database
            init_production_database()
        except Exception as fallback_error:
            print(f"Fallback database initialization also failed: {fallback_error}")
            # Continue anyway, database might already be initialized
    
    # Import and start the Flask app
    from app import app, initialize_app
    
    # Initialize the application
    initialize_app()
    
    # Get port from environment or use default
    port = int(os.getenv('PORT', 5000))
    host = os.getenv('HOST', '0.0.0.0')
    
    print(f"Starting server on {host}:{port}")
    
    # Start the Flask application
    app.run(host=host, port=port, debug=False)

if __name__ == "__main__":
    start_production()
