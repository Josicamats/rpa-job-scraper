from helpers.retry import retry

contador = {"intentos": 0}

@retry(veces=3, espera=0.5)
def funcion_que_falla():
    contador["intentos"] += 1
    print(f"Intento {contador['intentos']}")
    raise ValueError("error de prueba")

try:
    funcion_que_falla()
except ValueError:
    print(f"Falló después de {contador['intentos']} intentos — correcto")