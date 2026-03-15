import json
import logging
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
from config import SLACK_WEBHOOK_URL, TZ, INDICATOR_EMOJI, INDICATOR_LABEL, COMPONENT_STATUS_EMOJI, DAILY_REPORT_HOUR

logger = logging.getLogger(__name__)

STATUS_PAGE_URL = "https://status.tiendanube.com"


def _send(payload):
    if not SLACK_WEBHOOK_URL:
        logger.error("SLACK_WEBHOOK_URL no configurada.")
        return
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        SLACK_WEBHOOK_URL,
        data=data,
        headers={"Content-Type": "application/json"},
    )
    try:
        urllib.request.urlopen(req, timeout=10)
        logger.info("Notificación enviada a Slack.")
    except Exception as e:
        logger.error(f"Error enviando a Slack: {e}")


def _now_str():
    now = datetime.now(TZ)
    return now.strftime("%d/%m/%Y %H:%M") + " (AR)"


def _next_report_str():
    now = datetime.now(TZ)
    if now.hour < DAILY_REPORT_HOUR:
        next_report = now.replace(hour=DAILY_REPORT_HOUR, minute=0, second=0, microsecond=0)
    else:
        from datetime import timedelta
        next_report = (now + timedelta(days=1)).replace(
            hour=DAILY_REPORT_HOUR, minute=0, second=0, microsecond=0
        )
    return next_report.strftime("%d/%m/%Y %H:%M") + " (AR)"


def _format_incident(incident):
    name = incident.get("name", "Sin nombre")
    impact = incident.get("impact", "unknown")
    updates = incident.get("incident_updates", [])
    latest = updates[0].get("body", "") if updates else ""
    created = incident.get("created_at", "")[:16].replace("T", " ")
    return f"*{name}* (impacto: {impact})\n_{latest}_\nDesde: {created}"


def _format_maintenance(m):
    name = m.get("name", "Sin nombre")
    scheduled_for = m.get("scheduled_for", "")[:16].replace("T", " ")
    scheduled_until = m.get("scheduled_until", "")[:16].replace("T", " ")
    updates = m.get("incident_updates", [])
    latest = updates[0].get("body", "") if updates else ""
    return f"*{name}*\nDesde: {scheduled_for} hasta {scheduled_until}\n_{latest}_"


def send_daily_report(status):
    indicator = status["indicator"]
    emoji = INDICATOR_EMOJI.get(indicator, "❓")
    label = INDICATOR_LABEL.get(indicator, indicator)

    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": f"{emoji} Reporte diario Tiendanube Status", "emoji": True},
        },
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"*Estado general:* {emoji} {label}\n_{status['description']}_"},
        },
        {"type": "divider"},
    ]

    # Componentes afectados
    if status["affected_components"]:
        lines = []
        for c in status["affected_components"]:
            s = c.get("status", "unknown")
            e = COMPONENT_STATUS_EMOJI.get(s, "❓")
            lines.append(f"{e} *{c['name']}* — {s.replace('_', ' ')}")
        blocks.append({
            "type": "section",
            "text": {"type": "mrkdwn", "text": "*Componentes afectados:*\n" + "\n".join(lines)},
        })
        blocks.append({"type": "divider"})

    # Incidentes activos
    if status["incidents"]:
        text = "*Incidentes activos:*\n"
        text += "\n\n".join(_format_incident(i) for i in status["incidents"])
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": text}})
        blocks.append({"type": "divider"})

    # Mantenimientos próximos
    if status["upcoming_maintenances"]:
        text = "*Mantenimientos programados próximos:*\n"
        text += "\n\n".join(_format_maintenance(m) for m in status["upcoming_maintenances"])
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": text}})
        blocks.append({"type": "divider"})

    # Mantenimientos activos
    if status["active_maintenances"]:
        text = "*Mantenimientos en curso:*\n"
        text += "\n\n".join(_format_maintenance(m) for m in status["active_maintenances"])
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": text}})
        blocks.append({"type": "divider"})

    # Footer
    blocks.append({
        "type": "context",
        "elements": [
            {
                "type": "mrkdwn",
                "text": f"🕐 {_now_str()} | Próximo reporte: {_next_report_str()} | <{STATUS_PAGE_URL}|Ver status page>",
            }
        ],
    })

    _send({"blocks": blocks})


def send_alert(status):
    indicator = status["indicator"]
    emoji = INDICATOR_EMOJI.get(indicator, "❓")
    label = INDICATOR_LABEL.get(indicator, indicator)

    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": f"🚨 ALERTA: Problema detectado en Tiendanube", "emoji": True},
        },
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"*Estado:* {emoji} {label}\n_{status['description']}_"},
        },
        {"type": "divider"},
    ]

    if status["affected_components"]:
        lines = []
        for c in status["affected_components"]:
            s = c.get("status", "unknown")
            e = COMPONENT_STATUS_EMOJI.get(s, "❓")
            lines.append(f"{e} *{c['name']}* — {s.replace('_', ' ')}")
        blocks.append({
            "type": "section",
            "text": {"type": "mrkdwn", "text": "*Componentes afectados:*\n" + "\n".join(lines)},
        })
        blocks.append({"type": "divider"})

    if status["incidents"]:
        text = "*Incidentes activos:*\n"
        text += "\n\n".join(_format_incident(i) for i in status["incidents"])
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": text}})
        blocks.append({"type": "divider"})

    if status["active_maintenances"]:
        text = "*Mantenimientos en curso:*\n"
        text += "\n\n".join(_format_maintenance(m) for m in status["active_maintenances"])
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": text}})
        blocks.append({"type": "divider"})

    blocks.append({
        "type": "section",
        "text": {"type": "mrkdwn", "text": f"<{STATUS_PAGE_URL}|Ver página de status completa>"},
    })
    blocks.append({
        "type": "context",
        "elements": [{"type": "mrkdwn", "text": f"🕐 Detectado: {_now_str()}"}],
    })

    _send({"blocks": blocks})


def send_resolution(resolved_incident_names):
    names = "\n".join(f"• {n}" for n in resolved_incident_names)
    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": "✅ Incidente resuelto en Tiendanube", "emoji": True},
        },
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"Los siguientes incidentes fueron resueltos:\n{names}"},
        },
        {
            "type": "context",
            "elements": [{"type": "mrkdwn", "text": f"🕐 {_now_str()} | <{STATUS_PAGE_URL}|Ver status page>"}],
        },
    ]
    _send({"blocks": blocks})


def send_api_error(error_msg):
    _send({
        "blocks": [
            {
                "type": "header",
                "text": {"type": "plain_text", "text": "⚠️ Error de monitoreo Tiendanube", "emoji": True},
            },
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"No se pudo conectar a la API de status de Tiendanube.\n```{error_msg}```"},
            },
            {
                "type": "context",
                "elements": [{"type": "mrkdwn", "text": f"🕐 {_now_str()}"}],
            },
        ]
    })
