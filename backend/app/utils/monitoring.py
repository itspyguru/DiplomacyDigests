import time
import psutil
import logging
from typing import Dict, Any
from functools import wraps
from contextlib import asynccontextmanager

class PerformanceMonitor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    @asynccontextmanager
    async def monitor_processing_time(self, operation_name: str):
        """Context manager to monitor processing time"""
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        
        try:
            yield
            
        finally:
            end_time = time.time()
            end_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
            
            processing_time = end_time - start_time
            memory_usage = end_memory - start_memory
            
            metrics = {
                'operation': operation_name,
                'processing_time_seconds': round(processing_time, 2),
                'memory_usage_mb': round(memory_usage, 2),
                'peak_memory_mb': round(end_memory, 2)
            }
            
            self.logger.info(f"Performance metrics: {metrics}")
    
    def monitor_async_function(self, operation_name: str):
        """Decorator to monitor async function performance"""
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                async with self.monitor_processing_time(operation_name):
                    return await func(*args, **kwargs)
            return wrapper
        return decorator
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get current system metrics"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                'cpu_usage_percent': cpu_percent,
                'memory_usage_percent': memory.percent,
                'memory_available_mb': memory.available / 1024 / 1024,
                'memory_used_mb': memory.used / 1024 / 1024,
                'disk_usage_percent': disk.percent,
                'disk_free_gb': disk.free / 1024 / 1024 / 1024,
                'timestamp': time.time()
            }
        except Exception as e:
            self.logger.error(f"Failed to get system metrics: {e}")
            return {}
    
    async def log_processing_pipeline_metrics(
        self, 
        pipeline_start: float,
        steps_timing: Dict[str, float],
        file_sizes: Dict[str, int] = None
    ):
        """Log comprehensive pipeline metrics"""
        total_time = time.time() - pipeline_start
        
        metrics = {
            'total_processing_time': round(total_time, 2),
            'steps_timing': {k: round(v, 2) for k, v in steps_timing.items()},
            'system_metrics': await self.get_system_metrics()
        }
        
        if file_sizes:
            metrics['file_sizes'] = file_sizes
        
        self.logger.info(f"Pipeline metrics: {metrics}")

performance_monitor = PerformanceMonitor()