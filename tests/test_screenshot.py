from helpers.screenshot import capturar_error

ruta = capturar_error("test_paso")
print(f"Screenshot guardado en: {ruta}")
print(f"Existe el archivo: {ruta.exists()}")