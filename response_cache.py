#!/usr/bin/env python3
"""
Response caching system for AI responses to improve performance
"""
import hashlib
import json
import time
from typing import Dict, Any, Optional

class ResponseCache:
    def __init__(self, max_size: int = 100, ttl_seconds: int = 3600):
        """
        Initialize response cache
        
        Args:
            max_size: Maximum number of cached responses
            ttl_seconds: Time to live for cached responses in seconds
        """
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
    
    def _generate_cache_key(self, question: str, context: str = "") -> str:
        """Generate a cache key based on question and context"""
        # Normalize the input for consistent caching
        normalized_question = question.lower().strip()
        normalized_context = context.lower().strip() if context else ""
        
        # Create hash of the combined input
        combined_input = f"{normalized_question}|{normalized_context}"
        return hashlib.md5(combined_input.encode()).hexdigest()
    
    def get(self, question: str, context: str = "") -> Optional[Dict[str, Any]]:
        """
        Get cached response if available and not expired
        
        Args:
            question: User question
            context: Additional context
            
        Returns:
            Cached response dict or None if not found/expired
        """
        cache_key = self._generate_cache_key(question, context)
        
        if cache_key not in self.cache:
            return None
        
        cached_item = self.cache[cache_key]
        
        # Check if expired
        if time.time() - cached_item['timestamp'] > self.ttl_seconds:
            del self.cache[cache_key]
            return None
        
        print(f"Cache hit for question: {question[:50]}...")
        return cached_item['response']
    
    def set(self, question: str, response: Dict[str, Any], context: str = ""):
        """
        Cache a response
        
        Args:
            question: User question
            response: AI response dict
            context: Additional context
        """
        # Remove oldest entries if cache is full
        if len(self.cache) >= self.max_size:
            oldest_key = min(self.cache.keys(), 
                           key=lambda k: self.cache[k]['timestamp'])
            del self.cache[oldest_key]
        
        cache_key = self._generate_cache_key(question, context)
        
        self.cache[cache_key] = {
            'response': response,
            'timestamp': time.time(),
            'question': question[:100]  # Store partial question for debugging
        }
        
        print(f"Cached response for question: {question[:50]}...")
    
    def clear(self):
        """Clear all cached responses"""
        self.cache.clear()
        print("Response cache cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        current_time = time.time()
        valid_entries = 0
        expired_entries = 0
        
        for item in self.cache.values():
            if current_time - item['timestamp'] <= self.ttl_seconds:
                valid_entries += 1
            else:
                expired_entries += 1
        
        return {
            'total_entries': len(self.cache),
            'valid_entries': valid_entries,
            'expired_entries': expired_entries,
            'max_size': self.max_size,
            'ttl_seconds': self.ttl_seconds
        }

# Global cache instance
response_cache = ResponseCache(max_size=50, ttl_seconds=1800)  # 30 minutes TTL
