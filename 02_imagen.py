import pyautogui
import time

time.sleep(2)  # te da tiempo para poner el notepad en foco

location = pyautogui.locateOnScreen("boton_archivo.png", confidence=0.85)

if location:
    print(f"Encontrado en: {location}")
    pyautogui.click(pyautogui.center(location))
else:
    print("No encontrado")