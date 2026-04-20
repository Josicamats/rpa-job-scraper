import logging
from abc import ABC, abstractmethod
from pathlib import Path
from email.utils import formatdate, make_msgid

logger = logging.getLogger(__name__)


class MailerError(Exception):
    pass


class MailerBase(ABC):

    def __init__(self, destinatario: str):
        self.destinatario = destinatario

    @abstractmethod
    def enviar_exito(self, asunto: str, cuerpo: str, adjuntos: list[Path] = None):
        pass

    @abstractmethod
    def enviar_error(self, paso: str, error: Exception, adjuntos: list[Path] = None):
        pass


class OutlookMailer(MailerBase):

    def _crear_mail(self):
        try:
            import pythoncom
            import win32com.client
            pythoncom.CoInitialize()
            outlook = win32com.client.Dispatch("Outlook.Application")
            return outlook.CreateItem(0)
        except Exception as e:
            raise MailerError(f"Error al conectar con Outlook: {e}")

    def _adjuntar(self, mail, adjuntos: list[Path]):
        if adjuntos:
            for adjunto in adjuntos:
                mail.Attachments.Add(str(adjunto.resolve()))
                logger.info(f"Adjunto agregado: {adjunto}")

    def enviar_exito(self, asunto: str, cuerpo: str, adjuntos: list[Path] = None):
        try:
            import pythoncom
            mail = self._crear_mail()
            mail.To = self.destinatario
            mail.Subject = asunto
            mail.Body = cuerpo
            self._adjuntar(mail, adjuntos)
            mail.Send()
            pythoncom.CoUninitialize()
            logger.info(f"Email de éxito enviado a {self.destinatario}")
        except MailerError:
            raise
        except Exception as e:
            raise MailerError(f"Error al enviar email de éxito: {e}")

    def enviar_error(self, paso: str, error: Exception, adjuntos: list[Path] = None):
        try:
            import pythoncom
            mail = self._crear_mail()
            mail.To = self.destinatario
            mail.Subject = f"ERROR en bot — {paso}"
            mail.Body = f"El bot falló en el paso: {paso}\n\nDetalle del error:\n{str(error)}"
            self._adjuntar(mail, adjuntos)
            mail.Send()
            pythoncom.CoUninitialize()
            logger.info(f"Email de error enviado a {self.destinatario}")
        except MailerError:
            raise
        except Exception as e:
            raise MailerError(f"Error al enviar email de error: {e}")


class SMTPMailer(MailerBase):

    def __init__(self, destinatario: str, host: str, puerto: int, usuario: str, password: str):
        super().__init__(destinatario)
        self.host = host
        self.puerto = puerto
        self.usuario = usuario
        self.password = password

    def _construir_mensaje(self, asunto: str, cuerpo: str, adjuntos: list[Path] = None):
        try:
            from email.mime.multipart import MIMEMultipart
            from email.mime.text import MIMEText
            from email.mime.base import MIMEBase
            from email import encoders

            msg = MIMEMultipart()
            msg["From"] = self.usuario
            msg["To"] = self.destinatario
            msg["Subject"] = asunto
            msg["Date"] = formatdate(localtime=True)
            msg["Message-ID"] = make_msgid()
            msg.attach(MIMEText(cuerpo, "plain"))

            if adjuntos:
                for adjunto in adjuntos:
                    with open(adjunto, "rb") as f:
                        part = MIMEBase("application", "octet-stream")
                        part.set_payload(f.read())
                    encoders.encode_base64(part)
                    part.add_header("Content-Disposition", f"attachment; filename={adjunto.name}")
                    msg.attach(part)
                    logger.info(f"Adjunto agregado: {adjunto}")

            return msg
        except Exception as e:
            raise MailerError(f"Error al construir mensaje: {e}")

    def _enviar(self, msg):
        try:
            import smtplib
            with smtplib.SMTP(self.host, self.puerto) as server:
                server.starttls()
                server.login(self.usuario, self.password)
                server.send_message(msg)
        except Exception as e:
            raise MailerError(f"Error al enviar via SMTP: {e}")

    def enviar_exito(self, asunto: str, cuerpo: str, adjuntos: list[Path] = None):
        msg = self._construir_mensaje(asunto, cuerpo, adjuntos)
        self._enviar(msg)
        logger.info(f"Email de éxito enviado a {self.destinatario}")

    def enviar_error(self, paso: str, error: Exception, adjuntos: list[Path] = None):
        msg = self._construir_mensaje(
            asunto=f"ERROR en bot — {paso}",
            cuerpo=f"El bot falló en el paso: {paso}\n\nDetalle del error:\n{str(error)}",
            adjuntos=adjuntos
        )
        self._enviar(msg)
        logger.info(f"Email de error enviado a {self.destinatario}")