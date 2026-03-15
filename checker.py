import requests
import logging
from config import ENDPOINTS

logger = logging.getLogger(__name__)

RETRY_COUNT = 3
TIMEOUT = 10


def _get(url):
    for attempt in range(1, RETRY_COUNT + 1):
        try:
            resp = requests.get(url, timeout=TIMEOUT)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as e:
            logger.warning(f"Intento {attempt}/{RETRY_COUNT} fallido para {url}: {e}")
            if attempt == RETRY_COUNT:
                raise
    return None


def get_summary():
    return _get(ENDPOINTS["summary"])


def get_unresolved_incidents():
    data = _get(ENDPOINTS["incidents"])
    return data.get("incidents", [])


def get_upcoming_maintenances():
    data = _get(ENDPOINTS["maintenances_upcoming"])
    return data.get("scheduled_maintenances", [])


def get_active_maintenances():
    data = _get(ENDPOINTS["maintenances_active"])
    return data.get("scheduled_maintenances", [])


def get_full_status():
    """
    Retorna un dict con toda la información relevante del sistema.
    Puede lanzar excepción si la API no responde.
    """
    summary = get_summary()
    indicator = summary["status"]["indicator"]
    description = summary["status"]["description"]
    components = summary.get("components", [])
    incidents = summary.get("incidents", [])

    # Componentes no operacionales (excluyendo el componente raíz)
    affected_components = [
        c for c in components
        if c.get("status") != "operational" and not c.get("group", False)
    ]

    active_maintenances = get_active_maintenances()
    upcoming_maintenances = get_upcoming_maintenances()

    return {
        "indicator": indicator,
        "description": description,
        "components": components,
        "affected_components": affected_components,
        "incidents": incidents,
        "active_maintenances": active_maintenances,
        "upcoming_maintenances": upcoming_maintenances,
    }
