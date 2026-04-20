import subprocess
import time
import logging
from pywinauto import Application, Desktop

logger = logging.getLogger(__name__)


class WindowNotFoundError(Exception):
    pass


class WindowConnectionError(Exception):
    pass


def lanzar_y_conectar(exe: str, titulo_re: str, espera: float = 2.0):
    try:
        subprocess.Popen(exe)
        time.sleep(espera)

        ventanas = Desktop(backend="uia").windows(title_re=titulo_re)
        if not ventanas:
            raise WindowNotFoundError(f"No se encontró ventana con título: {titulo_re}")

        ventana = sorted(ventanas, key=lambda v: v.rectangle().left)[-1]
        app = Application(backend="uia").connect(handle=ventana.handle)
        ventana = app.top_window()
        ventana.set_focus()

        logger.info(f"Conectado a ventana: {titulo_re}")
        return app, ventana

    except WindowNotFoundError:
        raise
    except Exception as e:
        raise WindowConnectionError(f"Error al conectar con '{titulo_re}': {e}")