import RPi.GPIO as GPIO
import time
import board
import busio
import adafruit_ads1x15.ads1115 as ADS
from adafruit_ads1x15.analog_in import AnalogIn

# --- PIN CONFIGURATION (Tell M3 to use these exact BCM pins) ---
TRIG_GATE = 23
ECHO_GATE = 24
IR_SLOT1 = 27
IR_SLOT2 = 22

# --- SETUP ---
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# Gate Ultrasonic
GPIO.setup(TRIG_GATE, GPIO.OUT)
GPIO.setup(ECHO_GATE, GPIO.IN)

# Parking Slot IR Sensors
GPIO.setup(IR_SLOT1, GPIO.IN)
GPIO.setup(IR_SLOT2, GPIO.IN)

# Initialize ADC for MQ135 Gas Sensor
try:
    i2c = busio.I2C(board.SCL, board.SDA)
    ads = ADS.ADS1115(i2c)
    mq135_channel = AnalogIn(ads, ADS.P0)
    adc_ready = True
except Exception:
    print("[WARNING] ADC not found! Check I2C wiring.")
    adc_ready = False


# --- SENSOR FUNCTIONS ---

def car_at_gate():
    """Returns True if a car is less than 30cm from the gate."""
    GPIO.output(TRIG_GATE, False)
    time.sleep(0.01)
    
    GPIO.output(TRIG_GATE, True)
    time.sleep(0.00001)
    GPIO.output(TRIG_GATE, False)
    
    pulse_start, pulse_end = time.time(), time.time()
    timeout = time.time() + 0.05
    
    while GPIO.input(ECHO_GATE) == 0 and time.time() < timeout:
        pulse_start = time.time()
    while GPIO.input(ECHO_GATE) == 1 and time.time() < timeout:
        pulse_end = time.time()
        
    distance = (pulse_end - pulse_start) * 17150
    return distance < 30.0 # Adjust this threshold if needed!

def get_slot_status():
    """
    Reads the IR sensors. 
    Standard IR sensors return 0 (LOW) when an object is detected.
    """
    return {
        "slot1_occupied": GPIO.input(IR_SLOT1) == 0,
        "slot2_occupied": GPIO.input(IR_SLOT2) == 0
    }

def read_mq135():
    """Reads the analog gas value."""
    if adc_ready:
        return round(mq135_channel.voltage * 200, 2)
    return 350.0