"""
Live Supervisor Monitor - Zeigt echte laufende Prozesse und Aktivitäten
"""
import time
from datetime import datetime
from pathlib import Path

import psutil


class LiveSupervisorMonitor:
    """Monitor für laufende Supervisor-Prozesse und Aktivitäten"""

    def __init__(self):
        self.project_root = Path(__file__).parent
        self.log_file = self.project_root / 'supervisor.log'
        self.activity_log = []

    def get_running_processes(self):
        """Finde alle laufenden Python-Prozesse des Systems"""
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'cpu_percent', 'memory_info', 'create_time']):
            try:
                if proc.info['name'] == 'python' or proc.info['name'] == 'python3':
                    cmdline = ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
                    if 'supervisor.py' in cmdline:
                        uptime = time.time() - proc.info['create_time']
                        processes.append({'name': 'AQUAL Supervisor', 'pid': proc.info['pid'], 'status': '🟢 Running', 'cpu': f'{proc.info['cpu_percent']:.1f}%', 'memory': f'{proc.info['memory_info'].rss / 1024 / 1024:.1f}MB', 'uptime': self._format_uptime(uptime), 'cmdline': cmdline})
                    elif 'streamlit' in cmdline:
                        uptime = time.time() - proc.info['create_time']
                        processes.append({'name': 'Dashboard', 'pid': proc.info['pid'], 'status': '🟢 Running', 'cpu': f'{proc.info['cpu_percent']:.1f}%', 'memory': f'{proc.info['memory_info'].rss / 1024 / 1024:.1f}MB', 'uptime': self._format_uptime(uptime), 'cmdline': 'streamlit dashboard'})
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return processes

    def get_recent_activities(self):
        """Lese aktuelle Aktivitäten aus Log-Dateien"""
        activities = []
        if self.log_file.exists():
            try:
                with open(self.log_file, 'r') as f:
                    lines = f.readlines()[-10:]
                for line in lines:
                    if line.strip():
                        timestamp = datetime.now().strftime('%H:%M:%S')
                        activities.append({'time': timestamp, 'type': '🤖 SUPERVISOR', 'message': line.strip()[:80] + '...' if len(line.strip()) > 80 else line.strip(), 'source': 'supervisor.log'})
            except Exception as e:
                activities.append({'time': datetime.now().strftime('%H:%M:%S'), 'type': '⚠️ ERROR', 'message': f'Could not read supervisor log: {e}', 'source': 'monitor'})
        db_path = self.project_root / 'aqual_wisdom.sqlite'
        if db_path.exists():
            try:
                import sqlite3
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.execute('\n                        SELECT timestamp, pattern_detected, confidence \n                        FROM learning_events \n                        ORDER BY timestamp DESC \n                        LIMIT 3\n                    ')
                    for row in cursor.fetchall():
                        activities.append({'time': row[0][-8:], 'type': '🧠 LEARNING', 'message': f'Pattern detected: {row[1]}', 'confidence': f'{row[2]:.0%}', 'source': 'learning_db'})
                    cursor = conn.execute('\n                        SELECT created_at, title, priority \n                        FROM evolution_tasks \n                        ORDER BY created_at DESC \n                        LIMIT 2\n                    ')
                    for row in cursor.fetchall():
                        activities.append({'time': row[0][-8:], 'type': '🎯 EVOLVING', 'message': f'Task generated: {row[1][:50]}...', 'priority': f'P{row[2]}', 'source': 'evolution_db'})
            except Exception as e:
                activities.append({'time': datetime.now().strftime('%H:%M:%S'), 'type': '⚠️ ERROR', 'message': f'Could not read learning database: {e}', 'source': 'monitor'})
        activities.sort(key=lambda x: x['time'], reverse=True)
        return activities[:10]

    def get_system_metrics(self):
        """Hole aktuelle System-Metriken"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            return {'cpu_usage': cpu_percent, 'memory_usage': memory.percent, 'memory_available': f'{memory.available / 1024 / 1024 / 1024:.1f}GB', 'disk_usage': disk.percent, 'disk_free': f'{disk.free / 1024 / 1024 / 1024:.1f}GB'}
        except Exception as e:
            return {'cpu_usage': 0, 'memory_usage': 0, 'memory_available': 'N/A', 'disk_usage': 0, 'disk_free': 'N/A', 'error': str(e)}

    def get_learning_status(self):
        """Hole aktuellen Learning-Status"""
        try:
            db_path = self.project_root / 'aqual_wisdom.sqlite'
            if not db_path.exists():
                return {'status': 'No learning database found'}
            import sqlite3
            with sqlite3.connect(db_path) as conn:
                today = datetime.now().strftime('%Y-%m-%d')
                events_today = conn.execute('\n                    SELECT COUNT(*) FROM learning_events \n                    WHERE timestamp LIKE ?\n                ', (f'{today}%',)).fetchone()[0]
                total_tasks = conn.execute('SELECT COUNT(*) FROM evolution_tasks').fetchone()[0]
                pending_tasks = conn.execute("\n                    SELECT COUNT(*) FROM evolution_tasks WHERE status = 'pending'\n                ").fetchone()[0]
                last_event = conn.execute('\n                    SELECT timestamp, pattern_detected FROM learning_events \n                    ORDER BY timestamp DESC LIMIT 1\n                ').fetchone()
                return {'events_today': events_today, 'total_tasks': total_tasks, 'pending_tasks': pending_tasks, 'last_event': last_event[1] if last_event else 'None', 'last_event_time': last_event[0] if last_event else 'Never', 'status': 'Active' if events_today > 0 else 'Monitoring'}
        except Exception as e:
            return {'status': f'Error: {e}'}

    def _format_uptime(self, seconds):
        """Formatiere Uptime in lesbares Format"""
        hours = int(seconds // 3600)
        minutes = int(seconds % 3600 // 60)
        if hours > 0:
            return f'{hours}h {minutes}m'
        else:
            return f'{minutes}m'

    def get_live_status(self):
        """Hole kompletten Live-Status"""
        return {'timestamp': datetime.now().isoformat(), 'processes': self.get_running_processes(), 'activities': self.get_recent_activities(), 'system_metrics': self.get_system_metrics(), 'learning_status': self.get_learning_status()}
if __name__ == '__main__':
    monitor = LiveSupervisorMonitor()
    print('🔴 AQUAL Live Monitor')
    print('=' * 50)
    while True:
        try:
            status = monitor.get_live_status()
            print(f'\n⏰ {datetime.now().strftime('%H:%M:%S')} - Live Status:')
            print(f'\n🔄 Running Processes: {len(status['processes'])}')
            for proc in status['processes']:
                print(f'  • {proc['name']} (PID: {proc['pid']}) - {proc['status']} - CPU: {proc['cpu']} - RAM: {proc['memory']}')
            metrics = status['system_metrics']
            print(f'\n📊 System: CPU {metrics['cpu_usage']:.1f}% | RAM {metrics['memory_usage']:.1f}% | Disk {metrics['disk_usage']:.1f}%')
            learning = status['learning_status']
            print(f'\n🧠 Learning: {learning['status']} | Events today: {learning.get('events_today', 0)} | Tasks: {learning.get('pending_tasks', 0)} pending')
            print(f'\n📡 Recent Activities:')
            for activity in status['activities'][:5]:
                print(f'  {activity['time']} {activity['type']} {activity['message'][:60]}...')
            print('\n' + '=' * 50)
            time.sleep(5)
        except KeyboardInterrupt:
            print('\n👋 Monitor stopped.')
            break
        except Exception as e:
            print(f'❌ Error: {e}')
            time.sleep(5)
