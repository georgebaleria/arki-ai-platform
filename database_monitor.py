#!/usr/bin/env python3
"""
Database Monitor - Auto-sync system for real-time web page updates
Monitors database changes and triggers page updates automatically
"""
import os
import time
import json
import hashlib
from datetime import datetime
from typing import Dict, List, Any
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from threading import Thread
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseMonitor:
    def __init__(self, app: Flask, db: SQLAlchemy):
        self.app = app
        self.db = db
        self.cache_file = 'law_cache.json'
        self.last_hash = None
        self.is_monitoring = False
        self.monitor_thread = None
        
        # Initialize cache
        self._load_cache()
        
        # Set up database event listeners
        self._setup_event_listeners()
        
    def _load_cache(self):
        """Load cached law data"""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    self.cache_data = json.load(f)
            else:
                self.cache_data = {'laws': [], 'last_updated': None}
        except Exception as e:
            logger.error(f"Error loading cache: {e}")
            self.cache_data = {'laws': [], 'last_updated': None}
    
    def _save_cache(self, laws_data: List[Dict]):
        """Save law data to cache"""
        try:
            cache_data = {
                'laws': laws_data,
                'last_updated': datetime.utcnow().isoformat(),
                'count': len(laws_data)
            }
            
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, indent=2, ensure_ascii=False)
            
            self.cache_data = cache_data
            logger.info(f"Cache updated with {len(laws_data)} laws")
            
        except Exception as e:
            logger.error(f"Error saving cache: {e}")
    
    def _generate_hash(self, data: List[Dict]) -> str:
        """Generate hash for data to detect changes"""
        data_str = json.dumps(data, sort_keys=True, ensure_ascii=False)
        return hashlib.md5(data_str.encode()).hexdigest()
    
    def _setup_event_listeners(self):
        """Set up database event listeners for auto-sync"""
        from app import Law, Section
        
        # Event listeners will be set up after models are defined
        pass
    
    def _trigger_update(self):
        """Trigger cache update and page refresh"""
        try:
            # Use app context to access database
            with self.app.app_context():
                # Import models within app context to avoid circular imports
                from app import Law
                
                # Get current laws from database
                laws = Law.query.all()
                laws_data = []
                
                for law in laws:
                    laws_data.append({
                        'id': law.id,
                        'title': law.title,
                        'code': law.code,
                        'category': law.category,
                        'description': law.description,
                        'content': law.content[:500] + "..." if law.content and len(law.content) > 500 else law.content
                    })
                
                # Check if data has changed
                current_hash = self._generate_hash(laws_data)
                
                if current_hash != self.last_hash:
                    logger.info("Database changes detected, updating cache...")
                    self._save_cache(laws_data)
                    self.last_hash = current_hash
                    
                    # Trigger page updates
                    self._notify_pages_updated()
                    
        except Exception as e:
            logger.error(f"Error in trigger update: {e}")
    
    def _notify_pages_updated(self):
        """Notify that pages need to be updated"""
        # Create a flag file that pages can check
        try:
            with open('pages_updated.flag', 'w') as f:
                f.write(datetime.utcnow().isoformat())
            logger.info("Pages update notification sent")
        except Exception as e:
            logger.error(f"Error creating update flag: {e}")
    
    def get_cached_laws(self) -> Dict[str, Any]:
        """Get cached law data"""
        return self.cache_data
    
    def force_update(self):
        """Force a manual update of the cache"""
        logger.info("Force updating cache...")
        try:
            with self.app.app_context():
                # Import models within app context to avoid circular imports
                from app import Law
                
                # Get current laws from database
                laws = Law.query.all()
                laws_data = []
                
                for law in laws:
                    laws_data.append({
                        'id': law.id,
                        'title': law.title,
                        'code': law.code,
                        'category': law.category,
                        'description': law.description,
                        'content': law.content[:500] + "..." if law.content and len(law.content) > 500 else law.content
                    })
                
                # Force update cache
                self._save_cache(laws_data)
                self.last_hash = self._generate_hash(laws_data)
                
                # Trigger page updates
                self._notify_pages_updated()
                
        except Exception as e:
            logger.error(f"Error in force update: {e}")
    
    def start_monitoring(self):
        """Start background monitoring"""
        if not self.is_monitoring:
            self.is_monitoring = True
            self.monitor_thread = Thread(target=self._monitor_loop, daemon=True)
            self.monitor_thread.start()
            logger.info("Database monitoring started")
    
    def stop_monitoring(self):
        """Stop background monitoring"""
        self.is_monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1)
        logger.info("Database monitoring stopped")
    
    def _monitor_loop(self):
        """Background monitoring loop"""
        while self.is_monitoring:
            try:
                time.sleep(30)  # Check every 30 seconds
                if self.is_monitoring:
                    self._trigger_update()
            except Exception as e:
                logger.error(f"Error in monitor loop: {e}")
                time.sleep(60)  # Wait longer on error

# Global monitor instance
db_monitor = None

def init_database_monitor(app: Flask, db: SQLAlchemy):
    """Initialize the database monitor"""
    global db_monitor
    db_monitor = DatabaseMonitor(app, db)
    return db_monitor

def get_database_monitor():
    """Get the database monitor instance"""
    return db_monitor
