class BusinessException(Exception):
    """
    Error de negocio — el item tiene datos inválidos o incompletos.
    El bot continúa con el siguiente item y registra el error en el reporte.
    Ejemplo: campo vacío, monto negativo, cliente no encontrado.
    """
    pass

class SystemException(Exception):
    """
    Error de sistema — algo falló en la infraestructura o la app.
    El bot para todo, captura screenshot y manda email de error.
    Ejemplo: sistema legacy no responde, Excel no abre, timeout de conexión.
    """
    pass