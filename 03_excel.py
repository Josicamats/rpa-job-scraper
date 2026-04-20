import win32com.client
from pathlib import Path

excel = win32com.client.Dispatch("Excel.Application")
excel.Visible = True

ruta = str(Path("datos.xlsx").resolve())
wb = excel.Workbooks.Open(ruta)
ws = wb.Sheets(1)

fila = 2
while ws.Cells(fila, 1).Value is not None:
    nombre = ws.Cells(fila, 1).Value
    monto  = ws.Cells(fila, 2).Value
    print(f"{nombre} → ${monto}")
    
    # Escribir en columna C el monto con IVA
    ws.Cells(fila, 3).Value = float(monto) * 1.21
    fila += 1

wb.Save()
wb.Close()
excel.Quit()
print("Listo")