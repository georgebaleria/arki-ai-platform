#!/usr/bin/env python3
"""
Real-time Updater - Automatically updates web pages when database changes
"""
import os
import json
import time
from datetime import datetime
from typing import Dict, List, Any
from flask import Flask, jsonify, request
from threading import Thread
import logging

logger = logging.getLogger(__name__)

class RealTimeUpdater:
    def __init__(self, app: Flask):
        self.app = app
        self.update_flag_file = 'pages_updated.flag'
        self.last_check_time = time.time()
        self.clients = []  # For future WebSocket implementation
        
    def check_for_updates(self) -> Dict[str, Any]:
        """Check if pages need to be updated"""
        try:
            if os.path.exists(self.update_flag_file):
                # Get the timestamp of the flag file
                flag_time = os.path.getmtime(self.update_flag_file)
                
                if flag_time > self.last_check_time:
                    # Read the update timestamp
                    with open(self.update_flag_file, 'r') as f:
                        update_time = f.read().strip()
                    
                    # Load cached law data
                    cache_data = self._load_law_cache()
                    
                    self.last_check_time = flag_time
                    
                    return {
                        'updated': True,
                        'update_time': update_time,
                        'laws_count': cache_data.get('count', 0),
                        'laws': cache_data.get('laws', [])
                    }
            
            return {'updated': False}
            
        except Exception as e:
            logger.error(f"Error checking for updates: {e}")
            return {'updated': False, 'error': str(e)}
    
    def _load_law_cache(self) -> Dict[str, Any]:
        """Load cached law data"""
        try:
            cache_file = 'law_cache.json'
            if os.path.exists(cache_file):
                with open(cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {'laws': [], 'count': 0}
        except Exception as e:
            logger.error(f"Error loading law cache: {e}")
            return {'laws': [], 'count': 0}
    
    def get_law_categories(self) -> List[str]:
        """Get unique law categories from cache"""
        try:
            cache_data = self._load_law_cache()
            categories = set()
            
            for law in cache_data.get('laws', []):
                if law.get('category'):
                    categories.add(law['category'])
            
            return sorted(list(categories))
            
        except Exception as e:
            logger.error(f"Error getting categories: {e}")
            return []
    
    def get_law_summary(self) -> Dict[str, Any]:
        """Get summary of laws for homepage"""
        try:
            cache_data = self._load_law_cache()
            laws = cache_data.get('laws', [])
            
            # Group laws by category
            categories = {}
            for law in laws:
                category = law.get('category', 'Other')
                if category not in categories:
                    categories[category] = []
                categories[category].append(law)
            
            # Create summary
            summary = {
                'total_laws': len(laws),
                'categories': {},
                'last_updated': cache_data.get('last_updated')
            }
            
            for category, category_laws in categories.items():
                summary['categories'][category] = {
                    'count': len(category_laws),
                    'laws': [law['code'] for law in category_laws[:5]]  # Top 5 codes
                }
            
            return summary
            
        except Exception as e:
            logger.error(f"Error getting law summary: {e}")
            return {'total_laws': 0, 'categories': {}, 'last_updated': None}

# Global updater instance
realtime_updater = None

def init_realtime_updater(app: Flask):
    """Initialize the real-time updater"""
    global realtime_updater
    realtime_updater = RealTimeUpdater(app)
    return realtime_updater

def get_realtime_updater():
    """Get the real-time updater instance"""
    return realtime_updater
