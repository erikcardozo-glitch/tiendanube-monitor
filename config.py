import os
from zoneinfo import ZoneInfo

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")
DAILY_REPORT_HOUR = int(os.getenv("DAILY_REPORT_HOUR", "9"))

TZ = ZoneInfo("America/Argentina/Buenos_Aires")

BASE_URL = "https://status.tiendanube.com/api/v2"
ENDPOINTS = {
    "summary": f"{BASE_URL}/summary.json",
    "incidents": f"{BASE_URL}/incidents/unresolved.json",
    "maintenances_upcoming": f"{BASE_URL}/scheduled-maintenances/upcoming.json",
    "maintenances_active": f"{BASE_URL}/scheduled-maintenances/active.json",
}

INDICATOR_EMOJI = {
    "none": "✅",
    "minor": "⚠️",
    "major": "🔴",
    "critical": "🚨",
}

INDICATOR_LABEL = {
    "none": "Todo operativo",
    "minor": "Incidente menor",
    "major": "Incidente mayor",
    "critical": "Falla crítica",
}

COMPONENT_STATUS_EMOJI = {
    "operational": "✅",
    "degraded_performance": "🟡",
    "partial_outage": "🟠",
    "major_outage": "🔴",
    "under_maintenance": "🔧",
}
