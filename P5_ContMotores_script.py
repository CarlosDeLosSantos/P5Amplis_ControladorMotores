# -*- coding: utf-8 -*-

# ---------------------------------------------------------------------------------
# |                         Proyecto 5 Amp. Electronicos                        |
# |                          Controlador de Motores                            |
# |              (1. FSM; 2.Motor a Pasos; 3. Motor DC; 4. Servomotor)
# |				Por: CharIsNobody
# ---------------------------------------------------------------------------------
# 
# ---------------------------------------------------------------------------------
# |                  EL SCRIPTORIUM FINAL: EL GOLEM TETRACÉFALO                     |
# |                  (FSM + Stepper + Servo + DC Motor PWM)                       |
# ---------------------------------------------------------------------------------

import RPi.GPIO as GPIO
import time

# --- CONFIGURACIÓN DE PINES (El panel de control parece una ciudad) ---
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# ... (Pines de FSM, Stepper y Servo se mantienen igual que en el código anterior)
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
# Pines para el Servomotor
PIN_SERVO = 4
PIN_BOTON_SERVO_0 = 14
PIN_BOTON_SERVO_180 = 20

# --- ¡NUEVOS PINES PARA EL MOTOR DC Y SU CONTROL! ---
PIN_MOTOR_DC_PWM = 12 # Pin que enviará la señal PWM al MOSFET.
PIN_BOTON_VELOCIDAD = 21 # Botón para cambiar la velocidad del motor DC.

# Configuración de pines de salida
for pin in pines_fsm + pines_stepper + [PIN_SERVO, PIN_MOTOR_DC_PWM]:
    GPIO.setup(pin, GPIO.OUT, initial=GPIO.LOW)
# Configuración de pines de entrada (botones)
pines_botones = [PIN_BOTON_STEPPER, PIN_BOTON_SERVO_0, PIN_BOTON_SERVO_180, PIN_BOTON_VELOCIDAD]
for pin in pines_botones:
    GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

# --- CONFIGURACIÓN DE LA LÓGICA (El cerebro de cuatro núcleos) ---
# ... (Tiempos FSM, Lógica Stepper se mantienen igual)
# Tiempos para la FSM
TIEMPO_ESTADO_ESPERA, TIEMPO_ESTADO_ADVERTENCIA, TIEMPO_ESTADO_ACTIVO = 5, 3, 8
# Lógica para el Motor a Pasos
SECUENCIA_PASOS = [[1,0,0,0], [0,1,0,0], [0,0,1,0], [0,0,0,1]]
RETARDO_PASO = 0.002

# Lógica del Servomotor
pwm_servo = GPIO.PWM(PIN_SERVO, 50)
pwm_servo.start(0)
DUTY_CYCLE_0_GRADOS, DUTY_CYCLE_180_GRADOS = 2.5, 12.5

# --- ¡NUEVA LÓGICA PARA EL MOTOR DC! ---
# Frecuencia para el PWM del motor DC. 1000 Hz es un buen punto de partida.
pwm_dc_motor = GPIO.PWM(PIN_MOTOR_DC_PWM, 1000)
# Definimos las dos velocidades como un porcentaje del ciclo de trabajo (0 a 100).
VELOCIDAD_BAJA = 40  # 40% de la potencia máxima.
VELOCIDAD_ALTA = 90  # 90% de la potencia máxima.
pwm_dc_motor.start(VELOCIDAD_BAJA) # El motor arrancará a velocidad baja.

# --- VARIABLES DE ESTADO ---
# ... (Las variables de FSM y Stepper se mantienen igual)
estado_actual_fsm = 'ESPERA'
timestamp_fsm = 0
paso_actual_stepper = 0
direccion_stepper = 1
timestamp_stepper = 0

# --- FUNCIONES AUXILIARES ---
# ... (Las funciones de FSM y Stepper se mantienen igual)
def apagar_todo_fsm():
    for pin in pines_fsm: GPIO.output(pin, GPIO.LOW)
def dar_un_paso(paso):
    for i in range(len(pines_stepper)): GPIO.output(pines_stepper[i], SECUENCIA_PASOS[paso][i])
def mover_servo(angulo):
    if angulo == 0: pwm_servo.ChangeDutyCycle(DUTY_CYCLE_0_GRADOS)
    elif angulo == 180: pwm_servo.ChangeDutyCycle(DUTY_CYCLE_180_GRADOS)
    time.sleep(0.5)
    pwm_servo.ChangeDutyCycle(0)

# --- EL CICLO PRINCIPAL (El director de la orquesta del apocalipsis) ---
print("Iniciando el Controlador Tetracéfalo...")
print("Presiona CTRL+C para inducir el coma.")

try:
    timestamp_fsm = time.time()
    # Inicializamos la FSM con el foco rojo
    GPIO.output(PIN_FOCO_ROJO, GPIO.HIGH)

    while True:
        # ----- SECCIÓN 1: LÓGICA DE LA MÁQUINA DE ESTADOS (FSM) -----
        # (El código de la FSM no cambia)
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
        # (El código del Stepper no cambia)
        direccion_stepper = -1 if GPIO.input(PIN_BOTON_STEPPER) == GPIO.HIGH else 1
        if time.time() - timestamp_stepper > RETARDO_PASO:
            dar_un_paso(paso_actual_stepper)
            paso_actual_stepper = (paso_actual_stepper + direccion_stepper) % len(SECUENCIA_PASOS)
            timestamp_stepper = time.time()

        # ----- SECCIÓN 3: LÓGICA DEL SERVOMOTOR -----
        # (El código del Servo no cambia)
        if GPIO.input(PIN_BOTON_SERVO_0) == GPIO.HIGH: mover_servo(0)
        if GPIO.input(PIN_BOTON_SERVO_180) == GPIO.HIGH: mover_servo(180)

        # ----- SECCIÓN 4: ¡NUEVA! LÓGICA DEL MOTOR DC (LOGICA DIRECTA) -----
        # Esta lógica es súper simple. Solo comprueba el botón y ajusta el PWM. LOGICA NO INVERSA
        #if GPIO.input(PIN_BOTON_VELOCIDAD) == GPIO.HIGH:
         #   pwm_dc_motor.ChangeDutyCycle(VELOCIDAD_ALTA) # Botón presionado -> velocidad alta.
        #else:
            #pwm_dc_motor.ChangeDutyCycle(VELOCIDAD_BAJA) # Botón no presionado -> velocidad baja.
         
         # ----- SECCIÓN 4: ¡NUEVA! LÓGICA DEL MOTOR DC (CON LÓGICA INVERTIDA) -----
        # Ahora, cuando el botón NO está presionado, queremos que el motor esté encendido (LOW).
        # Y cuando SÍ está presionado, queremos que se apague (HIGH).
        # Para PWM, 100% es apagado, 0% es máxima velocidad. ¡Al revés!
        
        if GPIO.input(PIN_BOTON_VELOCIDAD) == GPIO.HIGH:
            # Botón presionado -> velocidad alta (ciclo de trabajo bajo)
            pwm_dc_motor.ChangeDutyCycle(100 - VELOCIDAD_ALTA) 
        else:
            # Botón no presionado -> velocidad baja (ciclo de trabajo alto)
            pwm_dc_motor.ChangeDutyCycle(100 - VELOCIDAD_BAJA)
            
            

finally:
    print("\n¡Apagado de emergencia! Deteniendo todo y limpiando el desastre.")
    pwm_servo.stop()
    pwm_dc_motor.stop() # Detenemos el nuevo PWM también.
    GPIO.cleanup() # Liberamos todos los pines usados en esta sesión de locura.