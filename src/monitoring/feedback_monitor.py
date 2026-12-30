#!/usr/bin/env python3
"""
Feedback Monitoring System
Real-time monitoring for Feedback API and Dashboard performance
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict
import time

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('.mission_data/feedback_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class MonitoringMetrics:
    """Real-time monitoring metrics"""
    timestamp: str
    api_response_time: float
    error_rate: float
    active_users: int
    feedback_count: int
    system_health: str  # healthy, warning, critical
    alerts: List[str]

@dataclass
class FeedbackAlert:
    """System alert for monitoring"""
    alert_type: str
    severity: str
    message: str
    timestamp: str
    resolved: bool = False

class FeedbackMonitor:
    """Real-time monitoring system for Feedback API and Dashboard"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.metrics_file = project_root / ".mission_data" / "monitoring_metrics.json"
        self.alerts_file = project_root / ".mission_data" / "monitoring_alerts.json"
        self.feedback_data_file = project_root / "data" / "conversation_logs" / "conversations_202603.jsonl"
        
        self.metrics_history: List[MonitoringMetrics] = []
        self.active_alerts: List[FeedbackAlert] = []
        self.monitoring_active = False
        
        # Thresholds for alerts
        self.thresholds = {
            'api_response_time': 2.0,  # seconds
            'error_rate': 0.05,  # 5%
            'max_error_rate': 0.15,  # 15% critical
            'min_active_users': 1,
            'feedback_stale_hours': 24
        }
        
        self._initialize_monitoring()
    
    def _initialize_monitoring(self):
        """Initialize monitoring system"""
        self.metrics_file.parent.mkdir(exist_ok=True)
        self.alerts_file.parent.mkdir(exist_ok=True)
        
        # Load existing data
        self._load_metrics_history()
        self._load_active_alerts()
        
        logger.info("Feedback Monitor initialized")
    
    def _load_metrics_history(self):
        """Load historical metrics"""
        try:
            if self.metrics_file.exists():
                with open(self.metrics_file, 'r') as f:
                    data = json.load(f)
                    self.metrics_history = [
                        MonitoringMetrics(**item) for item in data
                    ]
                    logger.info(f"Loaded {len(self.metrics_history)} historical metrics")
        except Exception as e:
            logger.error(f"Error loading metrics history: {e}")
            self.metrics_history = []
    
    def _load_active_alerts(self):
        """Load active alerts"""
        try:
            if self.alerts_file.exists():
                with open(self.alerts_file, 'r') as f:
                    data = json.load(f)
                    self.active_alerts = [
                        FeedbackAlert(**item) for item in data if not item.get('resolved', True)
                    ]
                    logger.info(f"Loaded {len(self.active_alerts)} active alerts")
        except Exception as e:
            logger.error(f"Error loading alerts: {e}")
            self.active_alerts = []
    
    async def collect_metrics(self) -> MonitoringMetrics:
        """Collect current system metrics"""
        start_time = time.time()
        
        try:
            # API Response Time (simulate API call)
            api_response_time = await self._measure_api_response_time()
            
            # Error Rate (check recent feedback submissions)
            error_rate = await self._calculate_error_rate()
            
            # Active Users (check recent activity)
            active_users = await self._count_active_users()
            
            # Feedback Count (recent submissions)
            feedback_count = await self._count_recent_feedback()
            
            # System Health
            system_health = self._assess_system_health(
                api_response_time, error_rate, active_users
            )
            
            # Generate Alerts
            alerts = self._check_alerts(
                api_response_time, error_rate, active_users, feedback_count
            )
            
            metrics = MonitoringMetrics(
                timestamp=datetime.now().isoformat(),
                api_response_time=api_response_time,
                error_rate=error_rate,
                active_users=active_users,
                feedback_count=feedback_count,
                system_health=system_health,
                alerts=alerts
            )
            
            # Store metrics
            self.metrics_history.append(metrics)
            self._save_metrics()
            
            logger.info(f"Metrics collected: {system_health} health, {len(alerts)} alerts")
            return metrics
            
        except Exception as e:
            logger.error(f"Error collecting metrics: {e}")
            # Return degraded metrics
            return MonitoringMetrics(
                timestamp=datetime.now().isoformat(),
                api_response_time=999.0,
                error_rate=1.0,
                active_users=0,
                feedback_count=0,
                system_health="critical",
                alerts=[f"Monitoring error: {str(e)}"]
            )
        finally:
            collection_time = time.time() - start_time
            logger.debug(f"Metrics collection took {collection_time:.2f}s")
    
    async def _measure_api_response_time(self) -> float:
        """Measure Feedback API response time"""
        try:
            # Simulate API health check
            start_time = time.time()
            
            # Check if feedback API file exists and is accessible
            if self.feedback_data_file.exists():
                with open(self.feedback_data_file, 'r') as f:
                    lines = f.readlines()
                    # Simulate processing time
                    await asyncio.sleep(0.01)
            
            response_time = time.time() - start_time
            return min(response_time, 10.0)  # Cap at 10 seconds
            
        except Exception as e:
            logger.error(f"Error measuring API response time: {e}")
            return 999.0  # Very high response time indicates error
    
    async def _calculate_error_rate(self) -> float:
        """Calculate recent error rate from feedback data"""
        try:
            if not self.feedback_data_file.exists():
                return 0.0
            
            error_count = 0
            total_count = 0
            cutoff_time = datetime.now() - timedelta(hours=1)
            
            with open(self.feedback_data_file, 'r') as f:
                for line in f:
                    try:
                        data = json.loads(line.strip())
                        feedback_time = datetime.fromisoformat(data.get('timestamp', ''))
                        
                        if feedback_time > cutoff_time:
                            total_count += 1
                            # Check for error indicators in feedback
                            message = data.get('message', '').lower()
                            if any(keyword in message for keyword in ['error', 'failed', 'broken', 'not working']):
                                error_count += 1
                    except:
                        continue
            
            error_rate = error_count / max(total_count, 1)
            return error_rate
            
        except Exception as e:
            logger.error(f"Error calculating error rate: {e}")
            return 0.0
    
    async def _count_active_users(self) -> int:
        """Count active users in recent timeframe"""
        try:
            if not self.feedback_data_file.exists():
                return 0
            
            active_users = set()
            cutoff_time = datetime.now() - timedelta(minutes=30)
            
            with open(self.feedback_data_file, 'r') as f:
                for line in f:
                    try:
                        data = json.loads(line.strip())
                        feedback_time = datetime.fromisoformat(data.get('timestamp', ''))
                        
                        if feedback_time > cutoff_time:
                            # Extract user identifier (page or session)
                            user_id = data.get('page', 'unknown')
                            active_users.add(user_id)
                    except:
                        continue
            
            return len(active_users)
            
        except Exception as e:
            logger.error(f"Error counting active users: {e}")
            return 0
    
    async def _count_recent_feedback(self) -> int:
        """Count recent feedback submissions"""
        try:
            if not self.feedback_data_file.exists():
                return 0
            
            count = 0
            cutoff_time = datetime.now() - timedelta(hours=1)
            
            with open(self.feedback_data_file, 'r') as f:
                for line in f:
                    try:
                        data = json.loads(line.strip())
                        feedback_time = datetime.fromisoformat(data.get('timestamp', ''))
                        
                        if feedback_time > cutoff_time:
                            count += 1
                    except:
                        continue
            
            return count
            
        except Exception as e:
            logger.error(f"Error counting recent feedback: {e}")
            return 0
    
    def _assess_system_health(self, api_time: float, error_rate: float, active_users: int) -> str:
        """Assess overall system health"""
        if (api_time > self.thresholds['api_response_time'] * 2 or 
            error_rate > self.thresholds['max_error_rate']):
            return "critical"
        elif (api_time > self.thresholds['api_response_time'] or 
              error_rate > self.thresholds['error_rate']):
            return "warning"
        else:
            return "healthy"
    
    def _check_alerts(self, api_time: float, error_rate: float, active_users: int, feedback_count: int) -> List[str]:
        """Check for alert conditions"""
        alerts = []
        
        # API Response Time Alerts
        if api_time > self.thresholds['api_response_time'] * 2:
            alerts.append(f"CRITICAL: API response time {api_time:.2f}s")
        elif api_time > self.thresholds['api_response_time']:
            alerts.append(f"WARNING: API response time {api_time:.2f}s")
        
        # Error Rate Alerts
        if error_rate > self.thresholds['max_error_rate']:
            alerts.append(f"CRITICAL: Error rate {error_rate:.1%}")
        elif error_rate > self.thresholds['error_rate']:
            alerts.append(f"WARNING: Error rate {error_rate:.1%}")
        
        # Activity Alerts
        if active_users == 0 and feedback_count == 0:
            alerts.append("WARNING: No recent activity detected")
        
        # Store new alerts
        for alert_msg in alerts:
            severity = "CRITICAL" if "CRITICAL" in alert_msg else "WARNING"
            alert = FeedbackAlert(
                alert_type="system_performance",
                severity=severity,
                message=alert_msg,
                timestamp=datetime.now().isoformat()
            )
            self.active_alerts.append(alert)
        
        self._save_alerts()
        return alerts
    
    def _save_metrics(self):
        """Save metrics history"""
        try:
            # Keep only last 1000 entries
            recent_metrics = self.metrics_history[-1000:]
            
            with open(self.metrics_file, 'w') as f:
                json.dump([asdict(m) for m in recent_metrics], f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving metrics: {e}")
    
    def _save_alerts(self):
        """Save active alerts"""
        try:
            with open(self.alerts_file, 'w') as f:
                json.dump([asdict(a) for a in self.active_alerts], f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving alerts: {e}")
    
    async def start_monitoring(self, interval: int = 60):
        """Start continuous monitoring"""
        self.monitoring_active = True
        logger.info(f"Starting monitoring with {interval}s interval")
        
        try:
            while self.monitoring_active:
                metrics = await self.collect_metrics()
                
                # Log significant events
                if metrics.system_health == "critical":
                    logger.critical(f"CRITICAL SYSTEM STATE: {metrics.alerts}")
                elif metrics.system_health == "warning":
                    logger.warning(f"System warning: {metrics.alerts}")
                
                await asyncio.sleep(interval)
                
        except Exception as e:
            logger.error(f"Monitoring error: {e}")
        finally:
            logger.info("Monitoring stopped")
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring_active = False
        logger.info("Monitoring stop requested")
    
    def get_current_status(self) -> Dict[str, Any]:
        """Get current monitoring status"""
        if not self.metrics_history:
            return {
                "status": "no_data",
                "message": "No metrics collected yet"
            }
        
        latest = self.metrics_history[-1]
        return {
            "status": latest.system_health,
            "last_update": latest.timestamp,
            "api_response_time": latest.api_response_time,
            "error_rate": latest.error_rate,
            "active_users": latest.active_users,
            "feedback_count": latest.feedback_count,
            "active_alerts": len(self.active_alerts),
            "alerts": latest.alerts
        }
    
    def get_metrics_summary(self, hours: int = 24) -> Dict[str, Any]:
        """Get metrics summary for specified timeframe"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_metrics = [
            m for m in self.metrics_history 
            if datetime.fromisoformat(m.timestamp) > cutoff_time
        ]
        
        if not recent_metrics:
            return {"message": f"No data available for last {hours} hours"}
        
        return {
            "timeframe_hours": hours,
            "data_points": len(recent_metrics),
            "avg_response_time": sum(m.api_response_time for m in recent_metrics) / len(recent_metrics),
            "avg_error_rate": sum(m.error_rate for m in recent_metrics) / len(recent_metrics),
            "peak_active_users": max(m.active_users for m in recent_metrics),
            "total_feedback": sum(m.feedback_count for m in recent_metrics),
            "health_distribution": {
                "healthy": len([m for m in recent_metrics if m.system_health == "healthy"]),
                "warning": len([m for m in recent_metrics if m.system_health == "warning"]),
                "critical": len([m for m in recent_metrics if m.system_health == "critical"])
            }
        }

# CLI interface
async def main():
    """Main monitoring interface"""
    import sys
    
    project_root = Path(__file__).parent.parent.parent
    monitor = FeedbackMonitor(project_root)
    
    if len(sys.argv) > 1 and sys.argv[1] == "status":
        # Show current status
        status = monitor.get_current_status()
        print(json.dumps(status, indent=2))
        
        # Show 24h summary
        summary = monitor.get_metrics_summary(24)
        print("\n24h Summary:")
        print(json.dumps(summary, indent=2))
    else:
        # Start monitoring
        print("Starting Feedback Monitoring...")
        print("Press Ctrl+C to stop")
        
        try:
            await monitor.start_monitoring(interval=30)  # 30 second intervals for demo
        except KeyboardInterrupt:
            print("\nStopping monitoring...")
            monitor.stop_monitoring()

if __name__ == "__main__":
    asyncio.run(main())
