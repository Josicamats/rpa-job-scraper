from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

# Rutas
BASE_DIR = Path(__file__).parent
REPORTES_DIR = BASE_DIR / "reportes"
LOGS_DIR = BASE_DIR / "logs"
SCREENSHOTS_DIR = LOGS_DIR / "screenshots"

# Crear carpetas si no existen
REPORTES_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
SCREENSHOTS_DIR.mkdir(exist_ok=True)

# Email
MAIL_DESTINATARIO = os.getenv("MAIL_DESTINATARIO")
MAIL_HOST = os.getenv("MAIL_HOST")
MAIL_PUERTO = int(os.getenv("MAIL_PUERTO", 2525))
MAIL_USUARIO = os.getenv("MAIL_USUARIO")
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")

# Excepciones de negocio
class BE1_CampoVacio(Exception):
    pass

class BE2_MontoInvalido(Exception):
    pass

class BE3_ClienteNoEncontrado(Exception):
    pass