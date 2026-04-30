import cv2
import easyocr

print("[INIT] Loading EasyOCR Model...")
reader = easyocr.Reader(['en'], gpu=False) 

# Authorized License Plates
AUTHORIZED_PLATES = {"MH01AB1234", "MH04ZZ9999", "TEST"} 

def scan_plate(cap):
    ret, frame = cap.read()
    if not ret:
        return False, "CAM_ERROR"

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    small_frame = cv2.resize(gray, (640, 480)) 

    results = reader.readtext(small_frame, detail=0) 
    
    for text in results:
        clean_text = ''.join(e for e in text if e.isalnum()).upper()
        if clean_text in AUTHORIZED_PLATES:
            return True, clean_text
            
    return False, "UNKNOWN"