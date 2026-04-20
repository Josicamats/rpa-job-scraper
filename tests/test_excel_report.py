from helpers.excel_report import ExcelReport

reporte = ExcelReport("test_ventas")
reporte.agregar_encabezados(["Nombre", "Monto", "Con IVA"])
reporte.agregar_linea(["Carlos", 5000, 6050])
reporte.agregar_linea(["Lucas", 3000, 3630])
reporte.agregar_linea(["Pedro", 2000, 2420])
ruta = reporte.finalizar()

print(f"Reporte creado en: {ruta}")
print(f"Existe el archivo: {ruta.exists()}")