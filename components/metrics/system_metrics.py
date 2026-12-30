"""
Real-time System Metrics Component
Ersetzt simulierte Daten mit echten System-Metriken
"""

import psutil
from datetime import datetime
from typing import Dict, List, Optional

# GPUtil optional import
try:
    import GPUtil
    GPUTIL_AVAILABLE = True
except ImportError:
    GPUTIL_AVAILABLE = False

class SystemMetrics:
    """Echte System-Metriken statt simulierter Daten"""
    
    def __init__(self):
        self.last_update = None
        self.metrics_cache = {}
        self.cache_duration = 5  # Sekunden
    
    def get_cpu_metrics(self) -> Dict:
        """Echte CPU-Metriken"""
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        cpu_freq = psutil.cpu_freq()
        
        return {
            "usage": cpu_percent,
            "cores": cpu_count,
            "frequency": cpu_freq.current if cpu_freq else 0,
            "load_avg": psutil.getloadavg()[0] if hasattr(psutil, 'getloadavg') else 0
        }
    
    def get_memory_metrics(self) -> Dict:
        """Echte Memory-Metriken"""
        memory = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        return {
            "total": memory.total / (1024**3),  # GB
            "used": memory.used / (1024**3),     # GB
            "available": memory.available / (1024**3),  # GB
            "percent": memory.percent,
            "swap_total": swap.total / (1024**3),
            "swap_used": swap.used / (1024**3),
            "swap_percent": swap.percent
        }
    
    def get_gpu_metrics(self) -> Dict:
        """Echte GPU-Metriken (falls vorhanden)"""
        if not GPUTIL_AVAILABLE:
            return {
                "name": "GPU Monitor not available",
                "usage": 0,
                "memory_used": 0,
                "memory_total": 0,
                "memory_percent": 0,
                "temperature": 0,
                "note": "Install GPUtil: pip install GPUtil"
            }
        
        try:
            gpus = GPUtil.getGPUs()
            if gpus:
                gpu = gpus[0]  # Erste GPU
                return {
                    "name": gpu.name,
                    "usage": gpu.load * 100,  # Prozent
                    "memory_used": gpu.memoryUsed,  # MB
                    "memory_total": gpu.memoryTotal,  # MB
                    "memory_percent": (gpu.memoryUsed / gpu.memoryTotal) * 100,
                    "temperature": gpu.temperature
                }
        except Exception as e:
            pass
        
        return {
            "name": "No GPU detected",
            "usage": 0,
            "memory_used": 0,
            "memory_total": 0,
            "memory_percent": 0,
            "temperature": 0
        }
    
    def get_disk_metrics(self) -> Dict:
        """Echte Disk-Metriken"""
        disk = psutil.disk_usage('/')
        
        return {
            "total": disk.total / (1024**3),    # GB
            "used": disk.used / (1024**3),      # GB
            "free": disk.free / (1024**3),       # GB
            "percent": (disk.used / disk.total) * 100
        }
    
    def get_network_metrics(self) -> Dict:
        """Echte Network-Metriken"""
        net_io = psutil.net_io_counters()
        
        return {
            "bytes_sent": net_io.bytes_sent / (1024**2),    # MB
            "bytes_recv": net_io.bytes_recv / (1024**2),    # MB
            "packets_sent": net_io.packets_sent,
            "packets_recv": net_io.packets_recv
        }
    
    def get_all_metrics(self) -> Dict:
        """Alle System-Metriken in einem Call"""
        # Cache prüfen
        now = datetime.now()
        if (self.last_update and 
            (now - self.last_update).total_seconds() < self.cache_duration and 
            self.metrics_cache):
            return self.metrics_cache
        
        # Metriken sammeln
        metrics = {
            "timestamp": now.isoformat(),
            "cpu": self.get_cpu_metrics(),
            "memory": self.get_memory_metrics(),
            "gpu": self.get_gpu_metrics(),
            "disk": self.get_disk_metrics(),
            "network": self.get_network_metrics()
        }
        
        # Cache aktualisieren
        self.metrics_cache = metrics
        self.last_update = now
        
        return metrics
    
    def get_streamlit_metrics(self) -> List[Dict]:
        """Formatiert für Streamlit Darstellung"""
        metrics = self.get_all_metrics()
        
        return [
            {
                "name": "CPU Usage",
                "value": round(metrics["cpu"]["usage"], 1),
                "unit": "%",
                "color": "#FF6B6B" if metrics["cpu"]["usage"] > 80 else "#4ECDC4",
                "details": f"{metrics['cpu']['cores']} cores"
            },
            {
                "name": "Memory",
                "value": round(metrics["memory"]["used"], 1),
                "unit": "GB",
                "color": "#FF6B6B" if metrics["memory"]["percent"] > 80 else "#4ECDC4",
                "details": f"{metrics['memory']['percent']:.1f}% used"
            },
            {
                "name": "GPU Usage",
                "value": round(metrics["gpu"]["usage"], 1),
                "unit": "%",
                "color": "#FF6B6B" if metrics["gpu"]["usage"] > 80 else "#4ECDC4",
                "details": metrics["gpu"]["name"]
            },
            {
                "name": "Storage",
                "value": round(metrics["disk"]["used"], 0),
                "unit": "GB",
                "color": "#FF6B6B" if metrics["disk"]["percent"] > 80 else "#4ECDC4",
                "details": f"{metrics['disk']['percent']:.1f}% used"
            }
        ]

# Singleton für globale Verwendung
_system_metrics = SystemMetrics()

def get_system_metrics() -> SystemMetrics:
    """Global access to system metrics"""
    return _system_metrics
