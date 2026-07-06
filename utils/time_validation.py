import time
import random

def timer(minimo=3, maximo=8):
    tiempo = random.uniform(minimo, maximo)
    time.sleep(tiempo)
    print(f"Esperando {tiempo:.1f} segundos (comportamiento humano)")