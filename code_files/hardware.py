import RPi.GPIO as GPIO
import time

# --- PIN CONFIGURATION ---
SERVO_PIN = 18 
WARNING_LED = 17 # NEW: Plug the Red LED into GPIO 17 (Don't forget a resistor!)

# --- SETUP ---
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# LED Setup
GPIO.setup(WARNING_LED, GPIO.OUT)
GPIO.output(WARNING_LED, GPIO.LOW) # Ensure it starts OFF

# Servo Setup
GPIO.setup(SERVO_PIN, GPIO.OUT)
pwm = GPIO.PWM(SERVO_PIN, 50)
pwm.start(0)


# --- HARDWARE FUNCTIONS ---

def open_barrier():
    print("[HARDWARE] Barrier Opening...")
    pwm.ChangeDutyCycle(7.5) 
    time.sleep(1) 
    pwm.ChangeDutyCycle(0) 

def close_barrier():
    print("[HARDWARE] Barrier Closing...")
    pwm.ChangeDutyCycle(2.5) 
    time.sleep(1)
    pwm.ChangeDutyCycle(0)

def set_warning_led(is_active):
    """Turns the hazard LED on or off."""
    if is_active:
        GPIO.output(WARNING_LED, GPIO.HIGH)
    else:
        GPIO.output(WARNING_LED, GPIO.LOW)

def cleanup_gpio():
    pwm.stop()
    GPIO.cleanup()