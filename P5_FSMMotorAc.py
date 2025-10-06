# -*- coding: utf-8 -*-

#
# ---------------------------------------------------------------------------------
# |                         Proyecto 5 Amp. Electronicos                        |
# |                          Controlador de Motores                            |
# |              (1. FSM; 2.Motor a Pasos; 3. Motor DC; 4. Servomotor)
# |				Por: CharIsNobody
# ---------------------------------------------------------------------------------

# Primero, invocamos a los espíritus (bibliotecas) que nos darán poder.
import RPi.GPIO as GPIO  # El espíritu que controla los pines de la Pi.
import time              # El espíritu del tiempo, Chronos en versión digital.

# --- CONFIGURACIÓN DE PINES (Aquí le dices a la Pi qué agujero hace qué) ---
# Usa los números de pin BCM, que son los que tienen sentido (ej: GPIO 17).
# ¡NO LOS NÚMEROS FÍSICOS DE LA PLACA, INSENSATO!
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False) # Para que no nos moleste con advertencias triviales.

# Asigna cada pin a una variable con un nombre que hasta un niño entienda.
# Cambia estos números si usaste otros pines en tu conexión.
PIN_FOCO_ROJO = 17
PIN_FOCO_AMARILLO = 27
PIN_FOCO_VERDE = 22
PIN_MOTOR = 23

# Lista de todos los pines que usaremos, para manejarlos en manada después.
pines_de_salida = [PIN_FOCO_ROJO, PIN_FOCO_AMARILLO, PIN_FOCO_VERDE, PIN_MOTOR]

# Ahora configuramos todos nuestros pines como SALIDAS (OUT) y nos aseguramos
# de que empiecen APAGADOS (initial=GPIO.LOW). No queremos sustos al inicio.
for pin in pines_de_salida:
    GPIO.setup(pin, GPIO.OUT, initial=GPIO.LOW)

# --- CONFIGURACIÓN DE LA MÁQUINA DE ESTADOS (El Cerebro) ---

# Tiempos de espera para cada estado, en segundos. Cámbialos a tu gusto.
TIEMPO_ESTADO_ESPERA = 5  # Segundos con el foco rojo encendido.
TIEMPO_ESTADO_ADVERTENCIA = 3  # Segundos con el foco amarillo encendido.
TIEMPO_ESTADO_ACTIVO = 8 # Segundos con el motor y foco verde encendidos.

# --- FUNCIÓN AUXILIAR (El mayordomo que limpia todo) ---
def apagar_todo():
    """
    Esta función es nuestro botón de pánico y organizador.
    Se asegura de que todos los pines estén apagados antes de cambiar de estado.
    Evita que accidentalmente queden dos luces encendidas a la vez.
    """
    for pin in pines_de_salida:
        GPIO.output(pin, GPIO.LOW)

# --- EL CICLO PRINCIPAL DE LA VIDA (Y DE TU PROGRAMA) ---

print("Iniciando la gloriosa Máquina de Estados Finitos...")
print("Presiona CTRL+C para detener esta locura y volver a la realidad.")

# Usamos un bloque `try...finally` que es nuestro salvavidas.
# El `try` ejecuta el programa.
# El `finally` se ejecutará SIEMPRE al final (incluso si hay un error o si
# lo paramos con CTRL+C), asegurando que los pines GPIO se liberen.
# ¡SI NO HACES ESTO, LOS PINES PUEDEN QUEDARSE ACTIVOS O BLOQUEADOS!
try:
    # Definimos el estado inicial de nuestra máquina.
    estado_actual = 'ESPERA'

    # Este es el bucle infinito que mantendrá tu proyecto vivo para siempre... o
    # hasta que cortes la energía o presiones CTRL+C.
    while True:

        # El cerebro de la máquina: ¿En qué estado estamos ahora?
        if estado_actual == 'ESPERA':
            print(f"[{time.strftime('%H:%M:%S')}] Estado: ESPERA. Falta mucho...")
            apagar_todo() # Limpiamos antes de actuar.
            GPIO.output(PIN_FOCO_ROJO, GPIO.HIGH) # Encendemos el foco rojo.
            time.sleep(TIEMPO_ESTADO_ESPERA) # Esperamos el tiempo definido.
            estado_actual = 'ADVERTENCIA' # Cambiamos al siguiente estado.

        elif estado_actual == 'ADVERTENCIA':
            print(f"[{time.strftime('%H:%M:%S')}] Estado: ADVERTENCIA. ¡Prepárate!")
            apagar_todo()
            GPIO.output(PIN_FOCO_AMARILLO, GPIO.HIGH)
            time.sleep(TIEMPO_ESTADO_ADVERTENCIA)
            estado_actual = 'ACTIVO'

        elif estado_actual == 'ACTIVO':
            print(f"[{time.strftime('%H:%M:%S')}] Estado: ACTIVO. ¡ACCIÓN!")
            apagar_todo()
            # En este estado, encendemos DOS COSAS a la vez.
            GPIO.output(PIN_FOCO_VERDE, GPIO.HIGH)
            GPIO.output(PIN_MOTOR, GPIO.HIGH)
            time.sleep(TIEMPO_ESTADO_ACTIVO)
            estado_actual = 'ESPERA' # Volvemos al inicio para repetir el ciclo.

finally:
    # Esta es la parte más importante. Se ejecutará cuando el programa termine.
    print("\n¡Apagando todo y limpiando los pines! Adiós, mundo cruel.")
    GPIO.cleanup() # Libera los pines GPIO para que otros programas puedan usarlos.
