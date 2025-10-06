# -*- coding: utf-8 -*-
#
# ---------------------------------------------------------------------------------
# |                         Proyecto 5 Amp. Electronicos                        |
# |                          Controlador de Motores                            |
# |              (1. FSM; 2.Motor a Pasos; 3. Motor DC; 4. Servomotor)
# |				Por: CharIsNobody
# ---------------------------------------------------------------------------------
# ---------------------------------------------------------------------------------
# |                  CONJURO MUTANTE PARA CONTROL SIMULTÁNEO                      |
# |         (Máquina de Estados Finitos + Control de Motor a Pasos)               |
# ---------------------------------------------------------------------------------

import RPi.GPIO as GPIO
import time

# --- CONFIGURACIÓN DE PINES (Ahora con más cachivaches) ---
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# Pines para la Máquina de Estados Finitos (FSM) del ventilador
PIN_FOCO_ROJO = 17
PIN_FOCO_AMARILLO = 27
PIN_FOCO_VERDE = 22
PIN_MOTOR_AC = 23
pines_fsm = [PIN_FOCO_ROJO, PIN_FOCO_AMARILLO, PIN_FOCO_VERDE, PIN_MOTOR_AC]

# Pines para el Motor a Pasos (Stepper) y su botón de control
PIN_BOTON = 15  # El botón que invierte el giro
# Los 4 pines que van al driver ULN2003
IN1 = 19
IN2 = 18
IN3 = 5  # ¡OJO! Tu código usaba 17 y 16, que ya estaban en uso por la FSM.
IN4 = 6  # ¡Los he cambiado a pines libres! ¡REVISA TU CABLEADO!
pines_stepper = [IN1, IN2, IN3, IN4]
pines_todos = pines_fsm + pines_stepper + [PIN_BOTON]

# Configuración de todos los pines de salida
for pin in pines_fsm + pines_stepper:
    GPIO.setup(pin, GPIO.OUT, initial=GPIO.LOW)

# Configuración del pin del botón como ENTRADA con resistencia PULL_DOWN interna.
# Esto significa que leerá 0 (LOW) si no se presiona, y 1 (HIGH) si se presiona.
GPIO.setup(PIN_BOTON, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

# --- CONFIGURACIÓN DE LA LÓGICA (El Cerebro Multitarea) ---

# Tiempos para la FSM
TIEMPO_ESTADO_ESPERA = 5
TIEMPO_ESTADO_ADVERTENCIA = 3
TIEMPO_ESTADO_ACTIVO = 8

# Variables para el Motor a Pasos
# Esta es la secuencia de encendido de las bobinas. Es el "baile" que hace el motor.
SECUENCIA_PASOS = [[1,0,0,0], [0,1,0,0], [0,0,1,0], [0,0,0,1]]
# El retardo entre cada paso define la velocidad del motor. Más pequeño = más rápido.
RETARDO_PASO = 0.002 # 2 milisegundos

# --- VARIABLES DE ESTADO (La memoria de nuestro programa) ---

# Para la FSM
estado_actual_fsm = 'ESPERA'
timestamp_fsm = 0 # Guardará el momento del último cambio de estado.

# Para el Motor a Pasos
paso_actual_stepper = 0 # Para saber en qué paso de la secuencia estamos.
direccion_stepper = 1   # 1 para adelante, -1 para atrás.
timestamp_stepper = 0 # Guardará el momento del último paso del motor.

# --- FUNCIONES AUXILIARES (Los mayordomos) ---
def apagar_todo_fsm():
    for pin in pines_fsm:
        GPIO.output(pin, GPIO.LOW)

def dar_un_paso(paso):
    """Activa los pines del motor según la secuencia."""
    for i in range(len(pines_stepper)):
        GPIO.output(pines_stepper[i], SECUENCIA_PASOS[paso][i])

# --- EL CICLO PRINCIPAL (El bucle con insomnio) ---

print("Iniciando el glorioso Controlador Multitarea...")
print("Presiona CTRL+C para detener esta locura.")

try:
    timestamp_fsm = time.time() # ¡Inicializamos el reloj de la FSM!

    while True: # Este bucle ahora corre a toda velocidad, sin siestas.

        # ----- SECCIÓN 1: LÓGICA DE LA MÁQUINA DE ESTADOS (FSM) -----
        # Comprobamos si ya ha pasado el tiempo necesario para el estado actual.
        
        if estado_actual_fsm == 'ESPERA':
            if time.time() - timestamp_fsm > TIEMPO_ESTADO_ESPERA:
                print(f"[{time.strftime('%H:%M:%S')}] FSM: Cambiando a ADVERTENCIA")
                estado_actual_fsm = 'ADVERTENCIA'
                timestamp_fsm = time.time() # Reiniciamos el reloj para el nuevo estado.
                apagar_todo_fsm()
                GPIO.output(PIN_FOCO_AMARILLO, GPIO.HIGH)

        elif estado_actual_fsm == 'ADVERTENCIA':
            if time.time() - timestamp_fsm > TIEMPO_ESTADO_ADVERTENCIA:
                print(f"[{time.strftime('%H:%M:%S')}] FSM: Cambiando a ACTIVO")
                estado_actual_fsm = 'ACTIVO'
                timestamp_fsm = time.time()
                apagar_todo_fsm()
                GPIO.output(PIN_FOCO_VERDE, GPIO.HIGH)
                GPIO.output(PIN_MOTOR_AC, GPIO.HIGH)

        elif estado_actual_fsm == 'ACTIVO':
            if time.time() - timestamp_fsm > TIEMPO_ESTADO_ACTIVO:
                print(f"[{time.strftime('%H:%M:%S')}] FSM: Cambiando a ESPERA")
                estado_actual_fsm = 'ESPERA'
                timestamp_fsm = time.time()
                apagar_todo_fsm()
                GPIO.output(PIN_FOCO_ROJO, GPIO.HIGH)

        # ----- SECCIÓN 2: LÓGICA DEL MOTOR A PASOS (STEPPER) -----

        # Primero, leemos el botón para decidir la dirección.
        if GPIO.input(PIN_BOTON) == GPIO.HIGH:
            direccion_stepper = -1 # Invertimos la dirección
        else:
            direccion_stepper = 1  # Dirección normal

        # Ahora, comprobamos si ya pasó el tiempo para dar el siguiente paso.
        if time.time() - timestamp_stepper > RETARDO_PASO:
            # Damos el paso
            dar_un_paso(paso_actual_stepper)
            
            # Calculamos cuál será el siguiente paso basado en la dirección.
            paso_actual_stepper += direccion_stepper
            
            # Nos aseguramos de que el número de paso se mantenga en el rango (0 a 3)
            if paso_actual_stepper >= len(SECUENCIA_PASOS):
                paso_actual_stepper = 0
            elif paso_actual_stepper < 0:
                paso_actual_stepper = len(SECUENCIA_PASOS) - 1
            
            # Reiniciamos el reloj del motor para el siguiente paso.
            timestamp_stepper = time.time()

finally:
    print("\n¡Apagando todo y limpiando los pines! Adiós.")
    GPIO.cleanup()
