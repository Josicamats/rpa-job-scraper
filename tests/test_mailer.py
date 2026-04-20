from helpers.mailer import SMTPMailer
from helpers.screenshot import capturar_error
from pathlib import Path
import config

mailer = SMTPMailer(
    destinatario=config.MAIL_DESTINATARIO,
    host=config.MAIL_HOST,
    puerto=config.MAIL_PUERTO,
    usuario=config.MAIL_USUARIO,
    password=config.MAIL_PASSWORD
)

ruta_reporte = list(config.REPORTES_DIR.glob("*.xlsx"))[0]

mailer.enviar_exito(
    asunto="Test bot — éxito",
    cuerpo="El bot procesó correctamente los registros.",
    adjuntos=[ruta_reporte]
)
print("Email de éxito enviado")

# import time
# time.sleep(5)

# screenshot = capturar_error("test_error")

# mailer.enviar_error(
#     paso="test_paso_critico",
#     error=Exception("error de prueba"),
#     adjuntos=[screenshot]
# )
# print("Email de error enviado")