from pywinauto import Application
import subprocess
import time

subprocess.Popen("notepad.exe")
time.sleep(1)

app = Application(backend="uia").connect(title_re=".*Bloc de notas.*")
ventana = app.top_window()

print(ventana.print_control_identifiers())