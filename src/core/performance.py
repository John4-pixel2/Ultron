"""
Performance Optimization

Caching, database pooling, and async operations.
"""

from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from functools import wraps
import asyncio


class Cache:
    """Simple in-memory cache with TTL"""
    
    def __init__(self, default_ttl_seconds: int = 300):
        self.cache: Dict[str, Dict] = {}
        self.default_ttl = default_ttl_seconds
        
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key not in self.cache:
            return None
        
        entry = self.cache[key]
        
        # Check TTL
        if datetime.now() > entry["expires_at"]:
            del self.cache[key]
            return None
        
        return entry["value"]
        
    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None):
        """Set value in cache"""
        ttl = ttl_seconds or self.default_ttl
        self.cache[key] = {
            "value": value,
            "expires_at": datetime.now() + timedelta(seconds=ttl)
        }
        
    def clear(self):
        """Clear all cache entries"""
        self.cache.clear()
        
    def cleanup_expired(self):
        """Remove expired entries"""
        now = datetime.now()
        expired_keys = [
            key for key, entry in self.cache.items()
            if now > entry["expires_at"]
        ]
        for key in expired_keys:
            del self.cache[key]


def cached(ttl_seconds: int = 300):
    """Decorator for caching function results"""
    cache = Cache(ttl_seconds)
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Create cache key from function name and arguments
            cache_key = f"{func.__name__}_{str(args)}_{str(kwargs)}"
            
            # Try to get from cache
            cached_value = cache.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache.set(cache_key, result, ttl_seconds)
            
            return result
        return wrapper
    return decorator


class DatabasePool:
    """Database connection pool simulation"""
    
    def __init__(self, max_connections: int = 10):
        self.max_connections = max_connections
        self.active_connections = 0
        self.connection_queue = asyncio.Queue()
        
    async def acquire(self):
        """Acquire a connection from the pool"""
        if self.active_connections < self.max_connections:
            self.active_connections += 1
            return {"id": self.active_connections}
        
        # Wait for a connection to be available
        return await self.connection_queue.get()
        
    async def release(self, connection: Dict):
        """Release a connection back to the pool"""
        await self.connection_queue.put(connection)
        
    def get_stats(self) -> Dict:
        """Get pool statistics"""
        return {
            "active_connections": self.active_connections,
            "max_connections": self.max_connections,
            "queue_size": self.connection_queue.qsize()
        }


class PerformanceMonitor:
    """Monitor and track performance metrics"""
    
    def __init__(self):
        self.metrics: Dict[str, List[float]] = {}
        
    def record_execution_time(self, operation: str, time_ms: float):
        """Record execution time for an operation"""
        if operation not in self.metrics:
            self.metrics[operation] = []
        self.metrics[operation].append(time_ms)
        
    def get_average_time(self, operation: str) -> Optional[float]:
        """Get average execution time for an operation"""
        if operation not in self.metrics or not self.metrics[operation]:
            return None
        return sum(self.metrics[operation]) / len(self.metrics[operation])
        
    def get_p95_time(self, operation: str) -> Optional[float]:
        """Get 95th percentile execution time"""
        if operation not in self.metrics or not self.metrics[operation]:
            return None
        sorted_times = sorted(self.metrics[operation])
        index = int(len(sorted_times) * 0.95)
        return sorted_times[index]
        
    def get_all_stats(self) -> Dict:
        """Get all performance statistics"""
        stats = {}
        for operation in self.metrics:
            stats[operation] = {
                "average": self.get_average_time(operation),
                "p95": self.get_p95_time(operation),
                "count": len(self.metrics[operation])
            }
        return stats


# Singleton instances
cache = Cache()
db_pool = DatabasePool()
performance_monitor = PerformanceMonitor()
