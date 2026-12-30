"""
🛡️ Supabase Health Monitor + Keep-Alive Watchdog

Verhindert dass Supabase in Sleep-Mode geht bei Inaktivität.
Überwacht Status und sendet regelmäßig Keep-Alive Pings.
"""

import asyncio
import logging
import time
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Callable, Dict, List, Optional
from dataclasses import dataclass, field


class SupabaseStatus(Enum):
    """Status des Supabase Servers"""
    ONLINE = "online"           # ✅ Alles OK
    SLOW = "slow"               # ⚠️ Langsam aber erreichbar
    SLEEPING = "sleeping"       # 😴 Im Sleep-Mode (wird aufgeweckt)
    OFFLINE = "offline"         # ❌ Nicht erreichbar
    UNKNOWN = "unknown"         # ❓ Noch nicht geprüft


@dataclass
class HealthCheckResult:
    """Ergebnis eines Health Checks"""
    timestamp: datetime
    status: SupabaseStatus
    response_time_ms: float
    last_ping: Optional[datetime] = None
    consecutive_failures: int = 0
    consecutive_slow: int = 0
    error_message: Optional[str] = None


@dataclass
class KeepAliveStats:
    """Statistik über Keep-Alive Aktivität"""
    pings_sent: int = 0
    pings_failed: int = 0
    last_successful_ping: Optional[datetime] = None
    avg_response_time_ms: float = 0.0
    wake_up_count: int = 0  # Wie oft mussten wir den Server aufwecken?


class SupabaseHealthMonitor:
    """
    🛡️ Supabase Health Monitor + Keep-Alive
    
    FEATURES:
    - Status-Monitoring (Online/Slow/Sleeping/Offline)
    - Keep-Alive Pings (verhindert Sleep-Mode)
    - Health History (für Pattern-Erkennung)
    - Callbacks bei Status-Änderungen
    - Dashboard-Integration
    """
    
    def __init__(
        self,
        check_interval: int = 30,      # Alle 30s prüfen
        keep_alive_interval: int = 300,  # Alle 5min ping (Supabase free tier: 10min timeout)
        slow_threshold_ms: int = 2000,  # >2s = slow
        timeout_ms: int = 5000,          # >5s = offline
        health_history_size: int = 100,  # Letzte 100 Checks speichern
    ):
        self.check_interval = check_interval
        self.keep_alive_interval = keep_alive_interval
        self.slow_threshold_ms = slow_threshold_ms
        self.timeout_ms = timeout_ms
        
        self._running = False
        self._check_task: Optional[asyncio.Task] = None
        self._keep_alive_task: Optional[asyncio.Task] = None
        
        # Health History
        self._health_history: List[HealthCheckResult] = []
        self._history_size = health_history_size
        
        # Stats
        self.stats = KeepAliveStats()
        
        # Callbacks
        self._status_callbacks: List[Callable[[SupabaseStatus, HealthCheckResult], None]] = []
        self._current_status = SupabaseStatus.UNKNOWN
        
        # Supabase Client (lazy init)
        self._client = None
        self._client_available = False
        
        logging.info("🛡️ Supabase Health Monitor initialized")
    
    async def start(self):
        """Starte Monitoring + Keep-Alive"""
        if self._running:
            return
        
        self._running = True
        
        # Init client
        await self._init_client()
        
        # Starte Tasks
        self._check_task = asyncio.create_task(self._health_check_loop())
        self._keep_alive_task = asyncio.create_task(self._keep_alive_loop())
        
        logging.info(f"🛡️ Health Monitor started (check: {self.check_interval}s, keep-alive: {self.keep_alive_interval}s)")
    
    def stop(self):
        """Stoppe Monitoring"""
        self._running = False
        
        if self._check_task:
            self._check_task.cancel()
        if self._keep_alive_task:
            self._keep_alive_task.cancel()
        
        logging.info("🛡️ Health Monitor stopped")
    
    async def _init_client(self):
        """Initialize Supabase client - simplified version with HTTP ping"""
        try:
            # Check if env vars are available
            import os
            supabase_url = os.getenv('SUPABASE_URL')
            supabase_key = os.getenv('SUPABASE_KEY')
            
            if supabase_url and supabase_key:
                self._supabase_url = supabase_url
                self._supabase_key = supabase_key
                self._client_available = True
                logging.info("✅ Supabase credentials loaded for health monitoring")
            else:
                self._client_available = False
                logging.warning("⚠️ Supabase credentials not found in environment")
        except Exception as e:
            self._client_available = False
            logging.warning(f"⚠️ Supabase init failed: {e}")
    
    async def _health_check_loop(self):
        """Haupt-Loop für Health Checks"""
        while self._running:
            try:
                result = await self._do_health_check()
                self._add_to_history(result)
                
                # Status geändert?
                if result.status != self._current_status:
                    old_status = self._current_status
                    self._current_status = result.status
                    logging.info(f"🛡️ Supabase status changed: {old_status.value} → {result.status.value}")
                    
                    # Trigger callbacks
                    for callback in self._status_callbacks:
                        try:
                            callback(result.status, result)
                        except Exception as e:
                            logging.error(f"Status callback error: {e}")
                
                await asyncio.sleep(self.check_interval)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logging.error(f"Health check error: {e}")
                await asyncio.sleep(self.check_interval)
    
    async def _do_health_check(self) -> HealthCheckResult:
        """Führe einen Health Check durch"""
        if not self._client_available:
            return HealthCheckResult(
                timestamp=datetime.now(),
                status=SupabaseStatus.OFFLINE,
                response_time_ms=0,
                error_message="Supabase client not available"
            )
        
        start_time = time.time()
        
        try:
            # Einfache Query die wenig Ressourcen braucht
            result = await asyncio.wait_for(
                self._ping_supabase(),
                timeout=self.timeout_ms / 1000
            )
            
            elapsed_ms = (time.time() - start_time) * 1000
            
            # Bestimme Status
            if elapsed_ms > self.slow_threshold_ms:
                status = SupabaseStatus.SLOW
            else:
                status = SupabaseStatus.ONLINE
            
            return HealthCheckResult(
                timestamp=datetime.now(),
                status=status,
                response_time_ms=elapsed_ms,
                consecutive_slow=1 if status == SupabaseStatus.SLOW else 0
            )
            
        except asyncio.TimeoutError:
            elapsed_ms = (time.time() - start_time) * 1000
            return HealthCheckResult(
                timestamp=datetime.now(),
                status=SupabaseStatus.SLEEPING,  # Timeout = wahrscheinlich sleeping
                response_time_ms=elapsed_ms,
                error_message="Request timeout (server may be sleeping)"
            )
            
        except Exception as e:
            elapsed_ms = (time.time() - start_time) * 1000
            return HealthCheckResult(
                timestamp=datetime.now(),
                status=SupabaseStatus.OFFLINE,
                response_time_ms=elapsed_ms,
                error_message=str(e)
            )
    
    async def _ping_supabase(self):
        """Sende Ping zu Supabase via REST API"""
        if not self._client_available:
            return None
        
        # Einfacher HTTP GET auf den Health Endpoint oder Root
        import aiohttp
        
        # Supabase PostgREST endpoint
        rest_url = f"{self._supabase_url}/rest/v1/"
        
        headers = {
            "apikey": self._supabase_key,
            "Authorization": f"Bearer {self._supabase_key}"
        }
        
        async with aiohttp.ClientSession() as session:
            # Try a lightweight query - just check if the API responds
            async with session.get(rest_url, headers=headers, timeout=5) as response:
                return response.status == 200
    
    async def _keep_alive_loop(self):
        """Sende regelmäßige Keep-Alive Pings"""
        while self._running:
            try:
                # Warte bis zum nächsten Ping
                await asyncio.sleep(self.keep_alive_interval)
                
                if not self._client_available:
                    # Versuche Client neu zu initialisieren
                    await self._init_client()
                    if not self._client_available:
                        continue
                
                # Sende Ping
                start_time = time.time()
                try:
                    await asyncio.wait_for(
                        self._ping_supabase(),
                        timeout=10.0  # 10s Timeout für keep-alive
                    )
                    
                    elapsed_ms = (time.time() - start_time) * 1000
                    self.stats.pings_sent += 1
                    self.stats.last_successful_ping = datetime.now()
                    
                    # Berechne Durchschnitt
                    if self.stats.pings_sent == 1:
                        self.stats.avg_response_time_ms = elapsed_ms
                    else:
                        self.stats.avg_response_time_ms = (
                            self.stats.avg_response_time_ms * 0.9 + elapsed_ms * 0.1
                        )
                    
                    logging.debug(f"💓 Keep-Alive ping: {elapsed_ms:.1f}ms")
                    
                    # Waren wir gerade im Sleep-Mode?
                    if self._current_status == SupabaseStatus.SLEEPING:
                        self.stats.wake_up_count += 1
                        logging.info(f"⏰ Supabase wake-up #{self.stats.wake_up_count}")
                    
                except Exception as e:
                    self.stats.pings_failed += 1
                    logging.warning(f"💔 Keep-Alive ping failed: {e}")
                    
            except asyncio.CancelledError:
                break
            except Exception as e:
                logging.error(f"Keep-Alive loop error: {e}")
    
    def _add_to_history(self, result: HealthCheckResult):
        """Füge Ergebnis zur History hinzu"""
        self._health_history.append(result)
        
        # Begrenze History-Größe
        if len(self._health_history) > self._history_size:
            self._health_history = self._health_history[-self._history_size:]
    
    def on_status_change(self, callback: Callable[[SupabaseStatus, HealthCheckResult], None]):
        """Registriere Callback für Status-Änderungen"""
        self._status_callbacks.append(callback)
    
    def get_current_status(self) -> Dict:
        """Aktueller Status für Dashboard"""
        if not self._health_history:
            return {
                "status": "unknown",
                "message": "No health checks yet",
                "is_healthy": False
            }
        
        latest = self._health_history[-1]
        
        # Berechne Uptime
        online_count = sum(1 for h in self._health_history if h.status == SupabaseStatus.ONLINE)
        total_checks = len(self._health_history)
        uptime_pct = (online_count / total_checks * 100) if total_checks > 0 else 0
        
        return {
            "status": latest.status.value,
            "response_time_ms": round(latest.response_time_ms, 2),
            "last_check": latest.timestamp.isoformat(),
            "is_healthy": latest.status in [SupabaseStatus.ONLINE, SupabaseStatus.SLOW],
            "uptime_percent": round(uptime_pct, 1),
            "checks_total": total_checks,
            "checks_online": online_count,
            "consecutive_failures": latest.consecutive_failures,
            "keep_alive_stats": {
                "pings_sent": self.stats.pings_sent,
                "pings_failed": self.stats.pings_failed,
                "last_successful_ping": self.stats.last_successful_ping.isoformat() if self.stats.last_successful_ping else None,
                "avg_response_time_ms": round(self.stats.avg_response_time_ms, 2),
                "wake_up_count": self.stats.wake_up_count
            },
            "error_message": latest.error_message
        }
    
    def get_health_history(self, limit: int = 10) -> List[Dict]:
        """Health History für Charts"""
        return [
            {
                "timestamp": h.timestamp.isoformat(),
                "status": h.status.value,
                "response_time_ms": h.response_time_ms
            }
            for h in self._health_history[-limit:]
        ]


# ============================================================================
# STANDALONE KEEP-ALIVE SERVICE
# ============================================================================

class SupabaseKeepAliveService:
    """
    Standalone Service für Supabase Keep-Alive
    Läuft als Background-Prozess
    """
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.monitor = SupabaseHealthMonitor(
            check_interval=30,       # Alle 30s checken
            keep_alive_interval=240  # Alle 4min ping (unter dem 10min Free Tier Limit)
        )
    
    async def start(self):
        """Starte den Service"""
        logging.info("🛡️ Supabase Keep-Alive Service starting...")
        
        # Status-Change Handler
        self.monitor.on_status_change(self._on_status_change)
        
        # Starte Monitor
        await self.monitor.start()
        
        logging.info("✅ Supabase Keep-Alive Service running")
        logging.info("   Prevents sleep mode by pinging every 4 minutes")
    
    def stop(self):
        """Stoppe den Service"""
        self.monitor.stop()
        logging.info("🛑 Supabase Keep-Alive Service stopped")
    
    def _on_status_change(self, status: SupabaseStatus, result: HealthCheckResult):
        """Handler für Status-Änderungen"""
        if status == SupabaseStatus.OFFLINE:
            logging.error("🚨 Supabase is OFFLINE!")
        elif status == SupabaseStatus.SLEEPING:
            logging.warning("😴 Supabase is SLEEPING - sending wake-up ping...")
        elif status == SupabaseStatus.SLOW:
            logging.warning(f"⚠️ Supabase is SLOW ({result.response_time_ms:.0f}ms)")
        elif status == SupabaseStatus.ONLINE:
            logging.info(f"✅ Supabase is ONLINE ({result.response_time_ms:.0f}ms)")


# ============================================================================
# CLI / STANDALONE USAGE
# ============================================================================

async def main():
    """Standalone Keep-Alive Service"""
    import signal
    from pathlib import Path
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    project_root = Path(__file__).parent.parent.parent
    
    # Load env
    from dotenv import load_dotenv
    load_dotenv(project_root / ".env")
    
    service = SupabaseKeepAliveService(project_root)
    
    def signal_handler(sig, frame):
        print("\n🛑 Stopping Supabase Keep-Alive Service...")
        service.stop()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        await service.start()
        
        # Keep running
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        service.stop()


if __name__ == "__main__":
    import sys
    asyncio.run(main())
