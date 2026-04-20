import subprocess
import time
import pyautogui

subprocess.Popen("notepad.exe")
time.sleep(1)

pyautogui.typewrite("hola desde python", interval=0.05)