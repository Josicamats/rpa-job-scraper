import logging
import config
from helpers.retry import retry
from helpers.screenshot import capturar_error
from helpers.excel_report import ExcelReport
from helpers.mailer import SMTPMailer

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
logger = logging.getLogger(__name__)

# datos de prueba — después esto viene de un sistema legacy o de n8n
REGISTROS = [
    {"nombre": "Carlos", "monto": 5000},
    {"nombre": "Lucas",  "monto": 3000},
    {"nombre": "Pedro",  "monto": 2000},
    {"nombre": "Martin", "monto": 9000},
]

@retry(veces=3, espera=2.0)
def procesar_registros(reporte: ExcelReport):
    for reg in REGISTROS:
        reporte.agregar_linea([reg["nombre"], reg["monto"], reg["monto"] * 1.21])
        logger.info(f"Procesado: {reg['nombre']}")

def ejecutar(mailer):
    reporte = ExcelReport("reporte_ventas")
    reporte.agregar_encabezados(["Nombre", "Monto", "Con IVA"])

    try:
        procesar_registros(reporte)
        ruta = reporte.finalizar()
        mailer.enviar_exito(
            asunto="Reporte de ventas completado",
            cuerpo=f"Se procesaron {len(REGISTROS)} registros correctamente.",
            adjuntos=[ruta]
        )
        logger.info("Bot finalizado correctamente")

    except Exception as e:
        screenshot = capturar_error("procesar_registros")
        mailer.enviar_error(
            paso="procesar_registros",
            error=e,
            adjuntos=[screenshot]
        )
        logger.error(f"Bot falló: {e}")
        raise

if __name__ == "__main__":
    mailer = SMTPMailer(
        destinatario=config.MAIL_DESTINATARIO,
        host=config.MAIL_HOST,
        puerto=config.MAIL_PUERTO,
        usuario=config.MAIL_USUARIO,
        password=config.MAIL_PASSWORD
    )
    ejecutar(mailer)