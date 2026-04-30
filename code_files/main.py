import threading
import time
import cv2
from flask import Flask, jsonify, render_template

# --- IMPORT TEAM MODULES ---
from core.vision import scan_plate
from core.sensors import read_mq135, get_slot_status, car_at_gate
from core.hardware import open_barrier, close_barrier, set_warning_led, cleanup_gpio

app = Flask(__name__)

# --- GLOBAL STATE DICTIONARY ---
system_state = {
    "gas_ppm": 0.0,        
    "hazard_lockout": False,
    "slot1_occupied": False, 
    "slot2_occupied": False, 
    "last_plate": "NONE",
    "gate_open": False
}

# 🛑 IP CAMERA URL (Change this to your phone's IP) 🛑
IP_CAMERA_URL = "http://192.168.1.105:8080/video"


def environment_monitor_thread():
    """Thread 1: Monitors Gas, Slots, and Controls the Hazard LED."""
    print("[SYSTEM] Environment Monitor Thread Started.")
    while True:
        try:
            # 1. Update Air Quality
            ppm = read_mq135() 
            system_state["gas_ppm"] = ppm
            
            # Lockout logic + WARNING LED
            if ppm > 600.0:
                system_state["hazard_lockout"] = True
                set_warning_led(True) # TURN ON LED
            else:
                system_state["hazard_lockout"] = False
                set_warning_led(False) # TURN OFF LED
                
            # 2. Update Slot Occupancy (Now using IR Sensors)
            slots = get_slot_status()
            system_state["slot1_occupied"] = slots["slot1_occupied"]
            system_state["slot2_occupied"] = slots["slot2_occupied"]
            
        except Exception as e:
            print(f"[ERROR] Sensor read failed: {e}")
            
        time.sleep(1) 


def access_control_thread():
    """Thread 2: Uses Gate Ultrasonic to trigger the IP Camera."""
    print("[SYSTEM] Access Control Thread Started.")
    
    # Open the connection ONCE so it's ready instantly when a car arrives
    cap = cv2.VideoCapture(IP_CAMERA_URL)
    
    while True:
        if system_state["hazard_lockout"]:
            if system_state["gate_open"]:
                close_barrier()
                system_state["gate_open"] = False
            time.sleep(2) 
            continue
            
        # Trigger AI ONLY if Ultrasonic detects a car < 30cm from the gate
        if car_at_gate():
            print("[VISION] Car at gate! Processing Plate...")
            success, plate = scan_plate(cap)
            
            if success:
                if system_state["slot1_occupied"] and system_state["slot2_occupied"]:
                    print(f"[AUTH] {plate} recognized, but PARKING LOT IS FULL.")
                else:
                    print(f"[AUTH] Access Granted to {plate}. Opening Gate.")
                    system_state["last_plate"] = plate
                    system_state["gate_open"] = True
                    open_barrier()
                    
                    time.sleep(5) # Let car pass
                    
                    close_barrier()
                    system_state["gate_open"] = False
                    print("[SYSTEM] Gate Secured.")
            else:
                print("[AUTH] Unknown Vehicle or Plate Unreadable.")
                
            # Cooldown to prevent the Pi from spamming the AI on the same car
            time.sleep(5)
            
        time.sleep(0.5) # Poll the ultrasonic twice a second


# --- FLASK ROUTES FOR MEMBER 2 ---
@app.route('/')
def dashboard():
    return render_template('index.html')

@app.route('/api/status')
def get_status():
    return jsonify(system_state)

if __name__ == "__main__":
    try:
        threading.Thread(target=environment_monitor_thread, daemon=True).start()
        threading.Thread(target=access_control_thread, daemon=True).start()
        
        print("\n=============================================")
        print("[SENTINEL CORE ONLINE] API Running at Port 5000")
        print("=============================================\n")
        app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
        
    except KeyboardInterrupt:
        print("\n[SYSTEM] Shutting down gracefully...")
    finally:
        cleanup_gpio()
        print("[SYSTEM] Offline.")