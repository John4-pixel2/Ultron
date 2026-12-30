"""
Webhook Integration für externe Benachrichtigungen
"""

import json

import requests

from success_tracker.core import SuccessTracker


class WebhookNotifier:
    """Sendet Benachrichtigungen über Webhooks."""

    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url

    def send_quality_alert(self, report):
        """Sendet Quality Alert."""
        critical_alerts = [a for a in report.alerts if a["level"] == "critical"]
        if critical_alerts:
            message = {
                "text": f"🚨 Quality Alert für PythonProject10",
                "attachments": [
                    {
                        "color": "danger",
                        "fields": [
                            {
                                "title": "Status",
                                "value": report.summary["overall_health"],
                                "short": True,
                            },
                            {
                                "title": "Kritische Alerts",
                                "value": str(len(critical_alerts)),
                                "short": True,
                            },
                        ],
                    }
                ],
            }
            for alert in critical_alerts[:3]:
                message["attachments"][0]["fields"].append(
                    {
                        "title": alert["metric_name"],
                        "value": alert["message"],
                        "short": False,
                    }
                )
            try:
                response = requests.post(self.webhook_url, json=message, timeout=10)
                response.raise_for_status()
                print("✅ Webhook-Benachrichtigung gesendet")
            except Exception as e:
                print(f"❌ Fehler beim Senden der Webhook-Benachrichtigung: {e}")


tracker = SuccessTracker(".")
notifier = WebhookNotifier("https://hooks.slack.com/services/YOUR/WEBHOOK/URL")
report = tracker.generate_quality_report()
notifier.send_quality_alert(report)
