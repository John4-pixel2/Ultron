"""
Cost Tracking Initializer
Aktiviert Cost Tracking Service mit Alert-System für Master Sommelier
"""

import sys
from pathlib import Path
from typing import Optional, Callable, Dict, Any

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import logging

logger = logging.getLogger(__name__)


def initialize_cost_tracking(
    token_threshold: float = 0.8,
    cost_threshold: float = 10.0,
    monthly_token_limit: int = 6000000,
    alert_callback: Optional[Callable[[str, Dict[str, Any]], None]] = None
):
    """
    Initialisiert Cost Tracking Service mit Alert-System
    
    Args:
        token_threshold: Token-Nutzungsschwelle (default: 80%)
        cost_threshold: Kosten-Schwelle in USD (default: $10)
        monthly_token_limit: Monatliches Token-Limit (default: 6M für Groq)
        alert_callback: Custom callback für Alerts
    """
    try:
        from src.ai.cost_tracking_service import get_cost_tracking_service
        
        # Cost Tracking Service holen
        cost_tracker = get_cost_tracking_service()
        
        # Default Alert Callback wenn keiner angegeben
        if alert_callback is None:
            alert_callback = default_alert_callback
        
        # Alerts konfigurieren
        cost_tracker.configure_alerts(
            token_threshold=token_threshold,
            cost_threshold=cost_threshold,
            alert_callback=alert_callback
        )
        
        # Monatliches Token-Limit setzen
        cost_tracker.set_monthly_token_limit(monthly_token_limit)
        
        logger.info(f"✅ Cost Tracking Service aktiviert:")
        logger.info(f"   Token-Threshold: {token_threshold:.0%}")
        logger.info(f"   Cost-Threshold: ${cost_threshold:.2f}")
        logger.info(f"   Monthly Limit: {monthly_token_limit:,} tokens")
        
        return cost_tracker
        
    except Exception as e:
        logger.error(f"❌ Cost Tracking Initialisierung fehlgeschlagen: {e}")
        return None


def default_alert_callback(message: str, alert_data: Dict[str, Any]):
    """
    Default Alert Callback für Master Sommelier
    
    Args:
        message: Alert-Nachricht
        alert_data: Alert-Details
    """
    # Log Warning
    logger.warning(f"🚨 COST TRACKING ALERT: {message}")
    
    # Speichere Alert in Datei für Dashboard
    try:
        from datetime import datetime
        alerts_file = Path(__file__).parent.parent.parent / "data" / "cost_tracking" / "alerts.log"
        alerts_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(alerts_file, "a") as f:
            f.write(f"{datetime.now().isoformat()} - {message}\n")
            f.write(f"  Details: {alert_data}\n\n")
    except Exception as e:
        logger.error(f"Konnte Alert nicht speichern: {e}")
    
    # Hier könnten weitere Aktionen hinzugefügt werden:
    # - Telegram Bot Notification
    # - Email Notification
    # - Dashboard Update
    # - Master Sommelier Integration


def get_current_usage_status():
    """
    Gibt aktuellen Token-Nutzungs-Status zurück
    
    Returns:
        Dict mit aktuellen Nutzungsdaten
    """
    try:
        from src.ai.cost_tracking_service import get_cost_tracking_service
        
        cost_tracker = get_cost_tracking_service()
        usage = cost_tracker.get_current_month_usage()
        
        return {
            "status": usage["status"],
            "month": usage["month"],
            "tokens_used": usage["total_tokens"],
            "tokens_remaining": usage["remaining_tokens"],
            "usage_ratio": usage["usage_ratio"],
            "cost": usage["total_cost"],
            "usage_count": usage["usage_count"]
        }
    except Exception as e:
        logger.error(f"Konnte Nutzungs-Status nicht abrufen: {e}")
        return {
            "status": "error",
            "error": str(e)
        }


def print_usage_dashboard():
    """Druckt einfaches Usage-Dashboard"""
    usage = get_current_usage_status()
    
    if usage.get("status") == "error":
        print(f"❌ Fehler: {usage.get('error')}")
        return
    
    status_emoji = {
        "ok": "✅",
        "warning": "⚠️",
        "critical": "🚨"
    }
    
    print(f"\n📊 Token Usage Dashboard")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"Status: {status_emoji.get(usage['status'], '❓')} {usage['status'].upper()}")
    print(f"Month: {usage['month']}")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"Tokens Used: {usage['tokens_used']:,}")
    print(f"Tokens Remaining: {usage['tokens_remaining']:,}")
    print(f"Usage Ratio: {usage['usage_ratio']:.1%}")
    print(f"Cost: ${usage['cost']:.2f}")
    print(f"Requests: {usage['usage_count']}")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━\n")


# ═══════════════════════════════════════════════════════════
# Main Initialization
# ═══════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Cost Tracking initialisieren
    cost_tracker = initialize_cost_tracking()
    
    if cost_tracker:
        print("✅ Cost Tracking Service erfolgreich initialisiert")
        
        # Dashboard anzeigen
        print_usage_dashboard()
    else:
        print("❌ Cost Tracking Service Initialisierung fehlgeschlagen")
