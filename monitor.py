import argparse
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def run_check():
    from checker import get_full_status
    from notifier import send_alert, send_api_error
    logger.info("Ejecutando check de estado...")
    try:
        status = get_full_status()
    except Exception as e:
        logger.error(f"Error al consultar API: {e}")
        send_api_error(str(e))
        return
    has_problem = status["indicator"] != "none" or bool(status["active_maintenances"])
    if has_problem:
        logger.info("Problema detectado, enviando alerta.")
        send_alert(status)
    else:
        logger.info(f"Estado: {status['indicator']} — todo operativo.")


def run_daily_report():
    from checker import get_full_status
    from notifier import send_daily_report, send_api_error
    logger.info("Ejecutando reporte diario...")
    try:
        status = get_full_status()
    except Exception as e:
        logger.error(f"Error al consultar API: {e}")
        send_api_error(str(e))
        return
    send_daily_report(status)


def main():
    parser = argparse.ArgumentParser(description="Monitor de status de Tiendanube")
    parser.add_argument(
        "--mode",
        choices=["check", "daily-report"],
        default="check",
    )
    args = parser.parse_args()

    from config import SLACK_WEBHOOK_URL
    if not SLACK_WEBHOOK_URL:
        logger.error("SLACK_WEBHOOK_URL no está configurada.")
        sys.exit(1)

    if args.mode == "check":
        run_check()
    elif args.mode == "daily-report":
        run_daily_report()


if __name__ == "__main__":
    main()
