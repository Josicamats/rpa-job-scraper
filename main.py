import logging
import config
from helpers.screenshot import capturar_error
from helpers.excel_report import ExcelReport
from helpers.mailer import SMTPMailer
from config import BE1_CampoVacio, BE2_MontoInvalido, BE3_ClienteNoEncontrado

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(message)s"
)
logger = logging.getLogger(__name__)


# ── INIT ─────────────────────────────────────────────────────────
def init():
    logger.info("Iniciando bot")
    assert config.MAIL_DESTINATARIO, "Falta MAIL_DESTINATARIO en .env"
    assert config.MAIL_HOST,         "Falta MAIL_HOST en .env"
    assert config.MAIL_USUARIO,      "Falta MAIL_USUARIO en .env"
    assert config.MAIL_PASSWORD,     "Falta MAIL_PASSWORD en .env"
    logger.info("Configuración validada")


# ── PROCESS ──────────────────────────────────────────────────────
def process(item: dict, reporte: ExcelReport):
    logger.info(f"Procesando: {item['nombre']}")

    if not item.get("nombre"):
        raise BE1_CampoVacio(f"Nombre vacío — item: {item}")

    if not item.get("monto") or item["monto"] <= 0:
        raise BE2_MontoInvalido(f"Monto inválido: {item.get('monto')} — item: {item}")

    # ── acá va la lógica real del bot ──
    resultado = item["monto"] * 1.21

    reporte.agregar_linea([
        item["nombre"],
        item["monto"],
        resultado,
        "éxito"
    ])

    logger.info(f"OK: {item['nombre']}")


# ── END ──────────────────────────────────────────────────────────
def end(reporte: ExcelReport, mailer, errores: list, screenshot=None):
    ruta = reporte.finalizar()

    if errores:
        cuerpo = f"El bot finalizó con {len(errores)} errores:\n\n"
        cuerpo += "\n".join(errores)
        adjuntos = [ruta] + ([screenshot] if screenshot else [])
        mailer.enviar_error(
            paso="proceso",
            error=Exception(cuerpo),
            adjuntos=adjuntos
        )
    else:
        mailer.enviar_exito(
            asunto="Bot finalizado correctamente",
            cuerpo="Todos los items procesados sin errores.",
            adjuntos=[ruta]
        )

    logger.info("Bot finalizado")


# ── MAIN ─────────────────────────────────────────────────────────
if __name__ == "__main__":
    mailer = SMTPMailer(
        destinatario=config.MAIL_DESTINATARIO,
        host=config.MAIL_HOST,
        puerto=config.MAIL_PUERTO,
        usuario=config.MAIL_USUARIO,
        password=config.MAIL_PASSWORD
    )

    items = [
        {"nombre": "Carlos", "monto": 5000},
        {"nombre": "",       "monto": 3000},
        {"nombre": "Pedro",  "monto": -100},
        {"nombre": "Martin", "monto": 9000},
    ]

    reporte = ExcelReport("reporte_main")
    reporte.agregar_encabezados(["Nombre", "Monto", "Con IVA", "Estado"])
    errores = []
    screenshot = None

    init()

    for item in items:
        try:
            process(item, reporte)

        except (BE1_CampoVacio, BE2_MontoInvalido, BE3_ClienteNoEncontrado) as e:
            logger.warning(f"Business error: {e}")
            reporte.agregar_linea([item.get("nombre", ""), item.get("monto", ""), "", f"error: {e}"])
            errores.append(str(e))

        except Exception as e:
            screenshot = capturar_error(str(item.get("nombre", "system")))
            logger.error(f"System error: {e}")
            errores.append(f"SYSTEM ERROR: {e}")
            break

    end(reporte, mailer, errores, screenshot=screenshot)