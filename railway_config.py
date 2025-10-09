#!/usr/bin/env python3
"""
Railway-specific configuration for production deployment
This ensures the app works even if environment variables aren't set in Railway dashboard
"""
import os

def setup_railway_environment():
    """Setup Railway environment with fallback values"""
    
    # Set default values for Railway deployment
    if not os.getenv('DEEPSEEK_API_KEY'):
        # Use the API key directly for Railway (this will be overridden by env vars if set)
        os.environ['DEEPSEEK_API_KEY'] = 'sk-bb4e9ece522a4495adac9f993a844745'
    
    if not os.getenv('FLASK_ENV'):
        os.environ['FLASK_ENV'] = 'production'
    
    if not os.getenv('SECRET_KEY'):
        os.environ['SECRET_KEY'] = 'feade9b1149f95e2ea2cdb64c5e42bd4fc971da068c807ab06a8a4e9fe6dd869'
    
    if not os.getenv('DATABASE_URL'):
        os.environ['DATABASE_URL'] = 'sqlite:///architecture_laws.db'
    
    print("Railway environment configured successfully")

if __name__ == "__main__":
    setup_railway_environment()
