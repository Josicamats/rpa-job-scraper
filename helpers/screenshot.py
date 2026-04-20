import pyautogui
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


class ScreenshotError(Exception):
    pass


def capturar_error(paso: str) -> Path:
    try:
        carpeta = Path("logs/screenshots")
        carpeta.mkdir(parents=True, exist_ok=True)

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        ruta = carpeta / f"error_{paso}_{ts}.png"

        pyautogui.screenshot(str(ruta))
        logger.error(f"Screenshot guardado: {ruta}")

        return ruta
    except Exception as e:
        raise ScreenshotError(f"Error al capturar screenshot en paso '{paso}': {e}")