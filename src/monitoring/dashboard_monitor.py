#!/usr/bin/env python3
"""
Dashboard Monitoring System
Monitors Streamlit dashboard health and performance
"""

import asyncio
import json
import logging
import psutil
import requests
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict
import time

logger = logging.getLogger(__name__)

@dataclass
class DashboardMetrics:
    """Dashboard performance metrics"""
    timestamp: str
    dashboard_url: str
    response_time: float
    status_code: int
    cpu_usage: float
    memory_usage: float
    active_connections: int
    error_count: int
    health_status: str

class DashboardMonitor:
    """Monitor Streamlit dashboard health"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.metrics_file = project_root / ".mission_data" / "dashboard_metrics.json"
        
        # Dashboard URLs to monitor
        self.dashboard_urls = [
            "http://localhost:8501",  # Default Streamlit
            "http://localhost:8502",  # Alternative port
            "http://localhost:8503",  # Another port
            "http://localhost:8504",  # Modern Master Sommelier
        ]
        
        self.metrics_history: List[DashboardMetrics] = []
        self._initialize_monitoring()
    
    def _initialize_monitoring(self):
        """Initialize dashboard monitoring"""
        self.metrics_file.parent.mkdir(exist_ok=True)
        self._load_metrics_history()
        logger.info("Dashboard Monitor initialized")
    
    def _load_metrics_history(self):
        """Load historical dashboard metrics"""
        try:
            if self.metrics_file.exists():
                with open(self.metrics_file, 'r') as f:
                    data = json.load(f)
                    self.metrics_history = [
                        DashboardMetrics(**item) for item in data
                    ]
                    logger.info(f"Loaded {len(self.metrics_history)} dashboard metrics")
        except Exception as e:
            logger.error(f"Error loading dashboard metrics: {e}")
            self.metrics_history = []
    
    async def check_dashboard_health(self, url: str) -> DashboardMetrics:
        """Check individual dashboard health"""
        start_time = time.time()
        
        try:
            # Make HTTP request to dashboard
            response = requests.get(url, timeout=5)
            response_time = time.time() - start_time
            
            # Get system metrics
            cpu_usage = psutil.cpu_percent(interval=1)
            memory_usage = psutil.virtual_memory().percent
            
            # Determine health status
            if response.status_code == 200 and response_time < 2.0:
                health_status = "healthy"
            elif response.status_code == 200 and response_time < 5.0:
                health_status = "warning"
            else:
                health_status = "critical"
            
            metrics = DashboardMetrics(
                timestamp=datetime.now().isoformat(),
                dashboard_url=url,
                response_time=response_time,
                status_code=response.status_code,
                cpu_usage=cpu_usage,
                memory_usage=memory_usage,
                active_connections=1,  # Simplified
                error_count=1 if response.status_code != 200 else 0,
                health_status=health_status
            )
            
            logger.info(f"Dashboard {url}: {health_status} ({response_time:.2f}s)")
            return metrics
            
        except requests.exceptions.Timeout:
            logger.warning(f"Dashboard {url} timeout")
            return DashboardMetrics(
                timestamp=datetime.now().isoformat(),
                dashboard_url=url,
                response_time=999.0,
                status_code=0,
                cpu_usage=psutil.cpu_percent(),
                memory_usage=psutil.virtual_memory().percent,
                active_connections=0,
                error_count=1,
                health_status="critical"
            )
        except Exception as e:
            logger.error(f"Error checking dashboard {url}: {e}")
            return DashboardMetrics(
                timestamp=datetime.now().isoformat(),
                dashboard_url=url,
                response_time=999.0,
                status_code=0,
                cpu_usage=psutil.cpu_percent(),
                memory_usage=psutil.virtual_memory().percent,
                active_connections=0,
                error_count=1,
                health_status="critical"
            )
    
    async def collect_all_dashboard_metrics(self) -> List[DashboardMetrics]:
        """Collect metrics from all dashboards"""
        tasks = []
        for url in self.dashboard_urls:
            tasks.append(self.check_dashboard_health(url))
        
        # Run checks in parallel
        metrics_list = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions and keep valid metrics
        valid_metrics = []
        for result in metrics_list:
            if isinstance(result, DashboardMetrics):
                valid_metrics.append(result)
            else:
                logger.error(f"Dashboard check failed: {result}")
        
        # Store metrics
        self.metrics_history.extend(valid_metrics)
        self._save_metrics()
        
        return valid_metrics
    
    def _save_metrics(self):
        """Save dashboard metrics"""
        try:
            # Keep only last 500 entries
            recent_metrics = self.metrics_history[-500:]
            
            with open(self.metrics_file, 'w') as f:
                json.dump([asdict(m) for m in recent_metrics], f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving dashboard metrics: {e}")
    
    def get_dashboard_summary(self) -> Dict[str, Any]:
        """Get summary of all dashboard health"""
        if not self.metrics_history:
            return {"status": "no_data", "message": "No dashboard metrics collected"}
        
        # Get latest metrics for each dashboard
        latest_by_url = {}
        for metric in reversed(self.metrics_history[-100:]):  # Last 100 entries
            if metric.dashboard_url not in latest_by_url:
                latest_by_url[metric.dashboard_url] = metric
        
        summary = {
            "timestamp": datetime.now().isoformat(),
            "dashboards": {}
        }
        
        for url, metric in latest_by_url.items():
            summary["dashboards"][url] = {
                "status": metric.health_status,
                "response_time": metric.response_time,
                "status_code": metric.status_code,
                "cpu_usage": metric.cpu_usage,
                "memory_usage": metric.memory_usage,
                "last_check": metric.timestamp
            }
        
        # Overall health
        healthy_count = len([m for m in latest_by_url.values() if m.health_status == "healthy"])
        total_count = len(latest_by_url)
        
        summary["overall_health"] = "healthy" if healthy_count == total_count else "warning" if healthy_count > 0 else "critical"
        summary["healthy_dashboards"] = healthy_count
        summary["total_dashboards"] = total_count
        
        return summary

# CLI interface
async def main():
    """Main dashboard monitoring interface"""
    import sys
    
    project_root = Path(__file__).parent.parent.parent
    monitor = DashboardMonitor(project_root)
    
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        # Single check
        metrics = await monitor.collect_all_dashboard_metrics()
        summary = monitor.get_dashboard_summary()
        
        print("Dashboard Health Summary:")
        print(json.dumps(summary, indent=2))
        
        print(f"\nDetailed Metrics ({len(metrics)} dashboards):")
        for metric in metrics:
            print(f"- {metric.dashboard_url}: {metric.health_status} ({metric.response_time:.2f}s)")
    else:
        # Continuous monitoring
        print("Starting Dashboard Monitoring...")
        print("Press Ctrl+C to stop")
        
        try:
            while True:
                await monitor.collect_all_dashboard_metrics()
                await asyncio.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            print("\nStopping dashboard monitoring...")

if __name__ == "__main__":
    asyncio.run(main())
