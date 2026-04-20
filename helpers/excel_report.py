import win32com.client
import pythoncom
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

class ExcelReportError(Exception):
    pass

class ExcelReport:
    
    def __init__(self, nombre: str):
        try:
            pythoncom.CoInitialize()
            self.ruta = Path("reportes") / f"{nombre}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            self.excel = win32com.client.Dispatch("Excel.Application")
            self.excel.Visible = False
            self.wb = self.excel.Workbooks.Add()
            self.ws = self.wb.Sheets(1)
            self.fila_actual = 1
            logger.info(f"Reporte creado: {self.ruta}")
        except Exception as e:
            raise ExcelReportError(f"Error al crear reporte: {e}")

    def agregar_encabezados(self, columnas: list):
        try:
            for i, col in enumerate(columnas, start=1):
                self.ws.Cells(self.fila_actual, i).Value = col
            self.fila_actual += 1
            logger.info(f"Encabezados agregados: {columnas}")
        except Exception as e:
            raise ExcelReportError(f"Error al agregar encabezados: {e}")

    def agregar_linea(self, datos: list):
        try:
            for i, dato in enumerate(datos, start=1):
                self.ws.Cells(self.fila_actual, i).Value = dato
            self.fila_actual += 1
        except Exception as e:
            raise ExcelReportError(f"Error al agregar línea: {e}")

    def finalizar(self) -> Path:
        try:
            self.wb.SaveAs(str(self.ruta.resolve()))
            self.wb.Close()
            self.excel.Quit()
            pythoncom.CoUninitialize()
            logger.info(f"Reporte finalizado: {self.ruta}")
            return self.ruta
        except Exception as e:
            raise ExcelReportError(f"Error al finalizar reporte: {e}")