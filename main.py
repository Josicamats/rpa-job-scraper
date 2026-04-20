import logging
import config
from helpers.screenshot import capturar_error
from helpers.excel_report import ExcelReport
from helpers.mailer import SMTPMailer
from bots.job_scraper import scrapear_ofertas, SinResultadosError

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
logger = logging.getLogger(__name__)

def init():
    logger.info("Iniciando job scraper")
    assert config.MAIL_DESTINATARIO, "Falta MAIL_DESTINATARIO en .env"
    assert config.MAIL_HOST,         "Falta MAIL_HOST en .env"
    assert config.MAIL_USUARIO,      "Falta MAIL_USUARIO en .env"
    assert config.MAIL_PASSWORD,     "Falta MAIL_PASSWORD en .env"
    logger.info("Configuración validada")

def process(oferta: dict, reporte: ExcelReport):
    if not oferta.get("titulo"):
        raise ValueError(f"Oferta sin título: {oferta}")

    reporte.agregar_linea([
        oferta["titulo"],
        oferta["empresa"],
        oferta["ubicacion"],
        "éxito"
    ])
    logger.info(f"OK: {oferta['titulo']}")

def end(reporte: ExcelReport, mailer, errores: list, screenshot=None):
    ruta = reporte.finalizar()
    if errores:
        cuerpo = f"Scraper finalizó con {len(errores)} errores:\n\n" + "\n".join(errores)
        mailer.enviar_error("proceso", Exception(cuerpo), adjuntos=[ruta])
    else:
        mailer.enviar_exito(
            asunto="Ofertas de trabajo — reporte diario",
            cuerpo=f"Se encontraron ofertas. Ver reporte adjunto.",
            adjuntos=[ruta]
        )
    logger.info("Bot finalizado")

if __name__ == "__main__":
    mailer = SMTPMailer(
        destinatario=config.MAIL_DESTINATARIO,
        host=config.MAIL_HOST,
        puerto=config.MAIL_PUERTO,
        usuario=config.MAIL_USUARIO,
        password=config.MAIL_PASSWORD
    )

    init()

    try:
        ofertas = scrapear_ofertas("python")
    except SinResultadosError as e:
        logger.warning(f"Business: {e}")
        ofertas = []
    reporte = ExcelReport("ofertas_trabajo")
    reporte.agregar_encabezados(["Título", "Empresa", "Ubicación", "Estado"])
    errores = []
    screenshot = None

    for oferta in ofertas:
        try:
            process(oferta, reporte)
        except Exception as e:
            screenshot = capturar_error("scraper")
            logger.error(f"System error: {e}")
            errores.append(f"SYSTEM ERROR: {e}")
            break

    end(reporte, mailer, errores, screenshot=screenshot)