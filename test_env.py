#!/usr/bin/env python3
"""
Test environment variable loading
"""
import os
from dotenv import load_dotenv

def test_env_loading():
    """Test environment variable loading"""
    print("Testing environment variable loading...")
    
    # Test different loading methods
    print(f"1. System environment DEEPSEEK_API_KEY: {os.getenv('DEEPSEEK_API_KEY', 'Not found')[:20] + '...' if os.getenv('DEEPSEEK_API_KEY') else 'Not found'}")
    
    # Try loading from config files
    if os.path.exists('config.local.env'):
        load_dotenv('config.local.env')
        print(f"2. After loading config.local.env: {os.getenv('DEEPSEEK_API_KEY', 'Not found')[:20] + '...' if os.getenv('DEEPSEEK_API_KEY') else 'Not found'}")
    elif os.path.exists('config.env'):
        load_dotenv('config.env')
        print(f"3. After loading config.env: {os.getenv('DEEPSEEK_API_KEY', 'Not found')[:20] + '...' if os.getenv('DEEPSEEK_API_KEY') else 'Not found'}")
    
    # Test DeepSeek service initialization
    try:
        from deepseek_service import DeepSeekService
        service = DeepSeekService()
        print(f"4. DeepSeek service available: {service.is_available()}")
    except Exception as e:
        print(f"4. DeepSeek service error: {e}")

if __name__ == "__main__":
    test_env_loading()
