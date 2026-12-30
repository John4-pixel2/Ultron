#!/usr/bin/env python3
"""
🔍 Automated System Monitor for Master Sommelier + Verdent Hybrid System
Continuous monitoring, analysis, and proactive recommendations
"""

import asyncio
import json
import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any

import pandas as pd
import psutil
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

class AutomatedMonitor:
    """Automated monitoring system for proactive insights"""
    
    def __init__(self):
        self.monitoring_data = {
            "system_health": {},
            "agent_activity": {},
            "code_metrics": {},
            "security_status": {},
            "performance_trends": {}
        }
        self.alerts = []
        self.insights = []
        
    def analyze_system_health(self) -> Dict:
        """Analyze system health metrics"""
        try:
            # CPU and Memory
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # Project-specific metrics
            python_files = len(list(PROJECT_ROOT.rglob("*.py")))
            total_files = len(list(PROJECT_ROOT.rglob("*")))
            
            health_score = 100 - (cpu_percent + memory.percent) / 2
            
            return {
                "cpu_usage": cpu_percent,
                "memory_usage": memory.percent,
                "disk_usage": disk.percent,
                "python_files": python_files,
                "total_files": total_files,
                "health_score": health_score,
                "timestamp": datetime.now()
            }
        except Exception as e:
            return {"error": str(e), "timestamp": datetime.now()}
    
    def analyze_agent_activity(self) -> Dict:
        """Analyze agent activity and performance"""
        try:
            # Load agent config
            with open(PROJECT_ROOT / "config" / "agents.json", "r") as f:
                agents = json.load(f)
            
            # Simulate agent activity analysis
            active_agents = 0
            total_tasks = 0
            avg_success_rate = 0
            
            for agent in agents:
                # In real implementation, this would query actual agent status
                import random
                if random.random() > 0.3:  # 70% chance of being active
                    active_agents += 1
                    total_tasks += random.randint(10, 100)
                    avg_success_rate += random.uniform(0.8, 0.99)
            
            if len(agents) > 0:
                avg_success_rate /= len(agents)
            
            return {
                "total_agents": len(agents),
                "active_agents": active_agents,
                "total_tasks_completed": total_tasks,
                "average_success_rate": avg_success_rate,
                "agent_utilization": active_agents / len(agents) if len(agents) > 0 else 0,
                "timestamp": datetime.now()
            }
        except Exception as e:
            return {"error": str(e), "timestamp": datetime.now()}
    
    def analyze_code_quality(self) -> Dict:
        """Analyze code quality metrics"""
        try:
            python_files = list(PROJECT_ROOT.rglob("*.py"))
            
            total_lines = 0
            total_functions = 0
            total_classes = 0
            
            for py_file in python_files:
                try:
                    with open(py_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                        lines = content.split('\n')
                        total_lines += len([l for l in lines if l.strip() and not l.strip().startswith('#')])
                        total_functions += content.count('def ')
                        total_classes += content.count('class ')
                except:
                    continue
            
            avg_lines_per_file = total_lines / len(python_files) if python_files else 0
            
            return {
                "python_files": len(python_files),
                "total_lines_of_code": total_lines,
                "total_functions": total_functions,
                "total_classes": total_classes,
                "avg_lines_per_file": avg_lines_per_file,
                "code_complexity_score": min(100, (total_functions + total_classes) / max(1, total_lines) * 1000),
                "timestamp": datetime.now()
            }
        except Exception as e:
            return {"error": str(e), "timestamp": datetime.now()}
    
    def check_security_status(self) -> Dict:
        """Check security-related items"""
        try:
            security_issues = []
            
            # Check for exposed environment files
            env_files = list(PROJECT_ROOT.rglob(".env*"))
            exposed_env = [f for f in env_files if not any(ignore in str(f) for ignore in ['.gitignore', 'node_modules'])]
            
            if exposed_env:
                security_issues.append(f"Found {len(exposed_env)} potentially exposed environment files")
            
            # Check for sensitive file patterns
            sensitive_patterns = ['*.key', '*.pem', '*.p12', 'id_rsa', 'id_dsa']
            sensitive_files = []
            for pattern in sensitive_patterns:
                sensitive_files.extend(PROJECT_ROOT.rglob(pattern))
            
            if sensitive_files:
                security_issues.append(f"Found {len(sensitive_files)} sensitive files")
            
            # Check .gitignore coverage
            gitignore_path = PROJECT_ROOT / ".gitignore"
            gitignore_coverage = 0
            if gitignore_path.exists():
                with open(gitignore_path, 'r') as f:
                    gitignore_content = f.read()
                    if '.env.*' in gitignore_content:
                        gitignore_coverage += 50
                    if '*.key' in gitignore_content:
                        gitignore_coverage += 25
                    if '*.pem' in gitignore_content:
                        gitignore_coverage += 25
            
            security_score = max(0, 100 - len(security_issues) * 20)
            
            return {
                "security_issues": security_issues,
                "exposed_env_files": len(exposed_env),
                "sensitive_files_found": len(sensitive_files),
                "gitignore_coverage": gitignore_coverage,
                "security_score": security_score,
                "timestamp": datetime.now()
            }
        except Exception as e:
            return {"error": str(e), "timestamp": datetime.now()}
    
    def generate_insights(self) -> List[Dict]:
        """Generate proactive insights from monitoring data"""
        insights = []
        
        # System Health Insights
        system_health = self.monitoring_data.get("system_health", {})
        if system_health.get("health_score", 100) < 80:
            insights.append({
                "type": "performance",
                "title": "System Performance Degradation",
                "description": f"System health score is {system_health.get('health_score', 0):.1f}%. Consider optimization.",
                "priority": "high" if system_health.get("health_score", 100) < 70 else "medium",
                "confidence": 0.85,
                "action_items": [
                    "Check CPU-intensive processes",
                    "Optimize memory usage",
                    "Review disk space"
                ]
            })
        
        # Agent Activity Insights
        agent_activity = self.monitoring_data.get("agent_activity", {})
        if agent_activity.get("agent_utilization", 1.0) < 0.5:
            insights.append({
                "type": "optimization",
                "title": "Low Agent Utilization",
                "description": f"Only {agent_activity.get('agent_utilization', 0):.1%} of agents are active.",
                "priority": "medium",
                "confidence": 0.75,
                "action_items": [
                    "Activate idle Verdent agents",
                    "Review task distribution",
                    "Optimize agent workflows"
                ]
            })
        
        # Security Insights
        security_status = self.monitoring_data.get("security_status", {})
        if security_status.get("security_score", 100) < 90:
            insights.append({
                "type": "security",
                "title": "Security Vulnerabilities Detected",
                "description": f"Security score is {security_status.get('security_score', 0):.1f}%. Address security issues.",
                "priority": "high",
                "confidence": 0.90,
                "action_items": security_status.get("security_issues", [])
            })
        
        # Code Quality Insights
        code_metrics = self.monitoring_data.get("code_metrics", {})
        if code_metrics.get("avg_lines_per_file", 0) > 500:
            insights.append({
                "type": "quality",
                "title": "Large Files Detected",
                "description": f"Average file size is {code_metrics.get('avg_lines_per_file', 0):.0f} lines. Consider refactoring.",
                "priority": "medium",
                "confidence": 0.70,
                "action_items": [
                    "Break down large files",
                    "Improve code organization",
                    "Add modular design"
                ]
            })
        
        return insights
    
    def collect_all_metrics(self):
        """Collect all monitoring metrics"""
        print("🔍 Collecting system metrics...")
        
        self.monitoring_data["system_health"] = self.analyze_system_health()
        self.monitoring_data["agent_activity"] = self.analyze_agent_activity()
        self.monitoring_data["code_metrics"] = self.analyze_code_quality()
        self.monitoring_data["security_status"] = self.check_security_status()
        
        self.insights = self.generate_insights()
        
        print(f"✅ Collected metrics. Generated {len(self.insights)} insights.")
    
    def save_monitoring_report(self):
        """Save monitoring report to file"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "monitoring_data": self.monitoring_data,
            "insights": self.insights,
            "alerts": self.alerts
        }
        
        # Create reports directory if it doesn't exist
        reports_dir = PROJECT_ROOT / "reports" / "monitoring"
        reports_dir.mkdir(parents=True, exist_ok=True)
        
        # Save with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = reports_dir / f"monitoring_report_{timestamp}.json"
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"📊 Monitoring report saved: {report_file}")
        return report_file
    
    def run_continuous_monitoring(self, interval_minutes=5):
        """Run continuous monitoring"""
        print(f"🚀 Starting continuous monitoring (interval: {interval_minutes} minutes)")
        
        while True:
            try:
                self.collect_all_metrics()
                self.save_monitoring_report()
                
                # Print summary
                system_health = self.monitoring_data.get("system_health", {})
                print(f"📊 Health Score: {system_health.get('health_score', 0):.1f}% | Insights: {len(self.insights)}")
                
                time.sleep(interval_minutes * 60)
                
            except KeyboardInterrupt:
                print("\n⏹️ Monitoring stopped by user")
                break
            except Exception as e:
                print(f"❌ Monitoring error: {e}")
                time.sleep(30)  # Wait before retrying

def main():
    """Main monitoring function"""
    monitor = AutomatedMonitor()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--continuous":
        # Continuous monitoring mode
        interval = 5  # Default 5 minutes
        if len(sys.argv) > 2:
            interval = int(sys.argv[2])
        
        monitor.run_continuous_monitoring(interval)
    else:
        # One-time monitoring mode
        print("🔍 Running one-time system analysis...")
        monitor.collect_all_metrics()
        
        # Print summary
        print("\n📊 MONITORING SUMMARY")
        print("=" * 50)
        
        # System Health
        system_health = monitor.monitoring_data.get("system_health", {})
        print(f"🏥 System Health: {system_health.get('health_score', 0):.1f}%")
        print(f"💾 Memory Usage: {system_health.get('memory_usage', 0):.1f}%")
        print(f"🖥️ CPU Usage: {system_health.get('cpu_usage', 0):.1f}%")
        
        # Agent Activity
        agent_activity = monitor.monitoring_data.get("agent_activity", {})
        print(f"🤖 Active Agents: {agent_activity.get('active_agents', 0)}/{agent_activity.get('total_agents', 0)}")
        print(f"📋 Agent Utilization: {agent_activity.get('agent_utilization', 0):.1%}")
        
        # Security Status
        security_status = monitor.monitoring_data.get("security_status", {})
        print(f"🔒 Security Score: {security_status.get('security_score', 0):.1f}%")
        
        print(f"\n💡 Generated {len(monitor.insights)} insights")
        
        # Save report
        report_file = monitor.save_monitoring_report()
        
        # Display insights
        if monitor.insights:
            print("\n🎯 PROACTIVE INSIGHTS")
            print("=" * 50)
            for i, insight in enumerate(monitor.insights, 1):
                print(f"{i}. [{insight['priority'].upper()}] {insight['title']}")
                print(f"   {insight['description']}")
                if insight.get('action_items'):
                    print("   Actions:")
                    for action in insight['action_items']:
                        print(f"   • {action}")
                print()

if __name__ == "__main__":
    main()
