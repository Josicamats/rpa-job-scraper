from fastapi import FastAPI
from pydantic import BaseModel
from pathlib import Path
import win32com.client
import pyautogui
import subprocess
import time
import pythoncom

app = FastAPI()

@app.get("/")
def root():
    return {"status": "bot online"}

@app.post("/abrir-notepad")
def abrir_notepad():
    subprocess.Popen("notepad.exe")
    time.sleep(1)
    pyautogui.typewrite("ejecutado desde n8n", interval=0.05)
    return {"resultado": "ok", "mensaje": "notepad abierto y texto escrito"}

class Registro(BaseModel):
    nombre: str
    monto: float

@app.post("/agregar-registro")
def agregar_registro(registro: Registro):
    pythoncom.CoInitialize()
    excel = win32com.client.Dispatch("Excel.Application")
    excel.Visible = False
    ruta = str(Path("datos.xlsx").resolve())
    wb = excel.Workbooks.Open(ruta)
    ws = wb.Sheets(1)
    fila = 2
    while ws.Cells(fila, 1).Value is not None:
        fila += 1
    ws.Cells(fila, 1).Value = registro.nombre
    ws.Cells(fila, 2).Value = registro.monto
    ws.Cells(fila, 3).Value = registro.monto * 1.21
    wb.Save()
    wb.Close()
    excel.Quit()
    pythoncom.CoUninitialize()
    return {"resultado": "ok", "fila": fila, "nombre": registro.nombre}