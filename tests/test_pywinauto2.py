from pywinauto import Application, Desktop
import subprocess
import time

subprocess.Popen("notepad.exe")
time.sleep(2)

# Buscar la ventana más reciente de notepad
ventanas = Desktop(backend="uia").windows(title_re=".*Bloc de notas.*")
ventana = sorted(ventanas, key=lambda v: v.rectangle().left)[-1]

app = Application(backend="uia").connect(handle=ventana.handle)
ventana = app.top_window()

documento = ventana.child_window(control_type="Document")
documento.click_input()
documento.type_keys("hola desde pywinauto", with_spaces=True)

ventana.child_window(title="Archivo", control_type="MenuItem").click_input()
time.sleep(0.5)
print("Listo")