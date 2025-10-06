# -*- coding: utf-8 -*-
#
# ---------------------------------------------------------------------------------
# |                         Proyecto 5 Amp. Electronicos                        |
# |                          Controlador de Motores                            |
# |              (1. FSM; 2.Motor a Pasos; 3. Motor DC; 4. Servomotor)
# |				Por: CharIsNobody
# ---------------------------------------------------------------------------------
#
#
# ---------------------------------------------------------------------------------
# |                  CONJURO DEFINITIVO PARA CONTROLAR EL UNIVERSO                |
# |         (FSM + Stepper + Servo... ¿Qué será lo siguiente? ¿IA?)                |
# ---------------------------------------------------------------------------------

import RPi.GPIO as GPIO
import time

# --- CONFIGURACIÓN DE PINES (El panel de control se está llenando) ---
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# Pines para la Máquina de Estados Finitos (FSM)
PIN_FOCO_ROJO = 17
PIN_FOCO_AMARILLO = 27
PIN_FOCO_VERDE = 22
PIN_MOTOR_AC = 23
pines_fsm = [PIN_FOCO_ROJO, PIN_FOCO_AMARILLO, PIN_FOCO_VERDE, PIN_MOTOR_AC]

# Pines para el Motor a Pasos (Stepper)
PIN_BOTON_STEPPER = 15
IN1, IN2, IN3, IN4 = 19, 18, 5, 6
pines_stepper = [IN1, IN2, IN3, IN4]

# --- ¡NUEVOS PINES PARA EL SERVOMOTOR! ---
# ¡OJO! Tu código usaba pines OCUPADOS. Los he reasignado. ¡REVISA TU CABLEADO!
PIN_SERVO = 4            # El pin de señal del servo. Debe ser un pin con capacidad PWM.
PIN_BOTON_SERVO_0 = 14   # Botón para mover el servo a 0 grados.
PIN_BOTON_SERVO_180 = 20 # Botón para mover el servo a 180 grados.

# Configuración de todos los pines de salida
for pin in pines_fsm + pines_stepper + [PIN_SERVO]:
    GPIO.setup(pin, GPIO.OUT, initial=GPIO.LOW)

# Configuración de todos los botones como ENTRADA con PULL_DOWN
pines_botones = [PIN_BOTON_STEPPER, PIN_BOTON_SERVO_0, PIN_BOTON_SERVO_180]
for pin in pines_botones:
    GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

# --- CONFIGURACIÓN DE LA LÓGICA (El cerebro de tres cabezas) ---

# Tiempos para la FSM
TIEMPO_ESTADO_ESPERA, TIEMPO_ESTADO_ADVERTENCIA, TIEMPO_ESTADO_ACTIVO = 5, 3, 8

# Lógica para el Motor a Pasos
SECUENCIA_PASOS = [[1,0,0,0], [0,1,0,0], [0,0,1,0], [0,0,0,1]]
RETARDO_PASO = 0.002 # Velocidad del motor a pasos

# --- ¡NUEVA LÓGICA PARA EL SERVOMOTOR! ---
# Configuramos el pin del servo como una salida PWM (Modulación por Ancho de Pulso)
# La frecuencia estándar para servos es 50 Hz.
pwm_servo = GPIO.PWM(PIN_SERVO, 50)
pwm_servo.start(0) # Iniciamos el PWM, pero con un ciclo de trabajo de 0 para que no se mueva.

# Los servos se controlan con el "ciclo de trabajo" (duty cycle).
# Un valor de 2.5% suele ser 0 grados, y 12.5% son 180 grados.
# Puede que necesites ajustar estos valores para tu servo específico.
DUTY_CYCLE_0_GRADOS = 2.5
DUTY_CYCLE_180_GRADOS = 12.5

# --- VARIABLES DE ESTADO (La memoria multihilo) ---
estado_actual_fsm = 'ESPERA'
timestamp_fsm = 0
paso_actual_stepper = 0
direccion_stepper = 1
timestamp_stepper = 0

# --- FUNCIONES AUXILIARES (Los mayordomos sobrecargados) ---
def apagar_todo_fsm():
    for pin in pines_fsm: GPIO.output(pin, GPIO.LOW)

def dar_un_paso(paso):
    for i in range(len(pines_stepper)): GPIO.output(pines_stepper[i], SECUENCIA_PASOS[paso][i])

def mover_servo(angulo):
    """Mueve el servo al ángulo deseado (0 o 180)."""
    if angulo == 0:
        pwm_servo.ChangeDutyCycle(DUTY_CYCLE_0_GRADOS)
    elif angulo == 180:
        pwm_servo.ChangeDutyCycle(DUTY_CYCLE_180_GRADOS)
    # Damos un pequeño respiro para que el servo llegue a la posición
    # y evitamos que el programa se sature de comandos.
    time.sleep(0.5)
    # ¡IMPORTANTE! Devolvemos el ciclo a 0 para que el servo "descanse".
    # Esto evita que el servo zumbe o tiemble al mantener la posición.
    pwm_servo.ChangeDutyCycle(0)


# --- EL CICLO PRINCIPAL (El director de orquesta) ---
print("Iniciando el Controlador Trinitario Definitivo...")
print("Presiona CTRL+C para desatar el apocalipsis (o simplemente parar el script).")

try:
    timestamp_fsm = time.time() # Inicializamos el reloj de la FSM

    while True: # El bucle que nunca duerme.

        # ----- SECCIÓN 1: LÓGICA DE LA MÁQUINA DE ESTADOS (FSM) -----
        if estado_actual_fsm == 'ESPERA':
            if time.time() - timestamp_fsm > TIEMPO_ESTADO_ESPERA:
                estado_actual_fsm = 'ADVERTENCIA'; timestamp_fsm = time.time()
                apagar_todo_fsm(); GPIO.output(PIN_FOCO_AMARILLO, GPIO.HIGH)
        elif estado_actual_fsm == 'ADVERTENCIA':
            if time.time() - timestamp_fsm > TIEMPO_ESTADO_ADVERTENCIA:
                estado_actual_fsm = 'ACTIVO'; timestamp_fsm = time.time()
                apagar_todo_fsm(); GPIO.output(PIN_FOCO_VERDE, GPIO.HIGH); GPIO.output(PIN_MOTOR_AC, GPIO.HIGH)
        elif estado_actual_fsm == 'ACTIVO':
            if time.time() - timestamp_fsm > TIEMPO_ESTADO_ACTIVO:
                estado_actual_fsm = 'ESPERA'; timestamp_fsm = time.time()
                apagar_todo_fsm(); GPIO.output(PIN_FOCO_ROJO, GPIO.HIGH)

        # ----- SECCIÓN 2: LÓGICA DEL MOTOR A PASOS (STEPPER) -----
        direccion_stepper = -1 if GPIO.input(PIN_BOTON_STEPPER) == GPIO.HIGH else 1
        if time.time() - timestamp_stepper > RETARDO_PASO:
            dar_un_paso(paso_actual_stepper)
            paso_actual_stepper = (paso_actual_stepper + direccion_stepper) % len(SECUENCIA_PASOS)
            timestamp_stepper = time.time()

        # ----- SECCIÓN 3: ¡NUEVA! LÓGICA DEL SERVOMOTOR -----
        if GPIO.input(PIN_BOTON_SERVO_0) == GPIO.HIGH:
            print(f"[{time.strftime('%H:%M:%S')}] SERVO: Moviendo a 0 grados.")
            mover_servo(0)
        
        if GPIO.input(PIN_BOTON_SERVO_180) == GPIO.HIGH:
            print(f"[{time.strftime('%H:%M:%S')}] SERVO: Moviendo a 180 grados.")
            mover_servo(180)

finally:
    print("\n¡Limpieza general! Deteniendo PWM y liberando pines.")
    pwm_servo.stop() # Es vital detener el PWM antes de limpiar.
    GPIO.cleanup()
