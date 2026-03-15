import serial
import time
import pandas as pd

# --- Configuration ---
COM_PORT = 'COM5'   # ⚠️ Change this to your Arduino COM port
BAUD_RATE = 9600
OUTPUT_FILE = "live_sensor_data.csv"

# --- Connect to Arduino ---
ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=1)
time.sleep(2)
print("✅ Connected to Arduino on", COM_PORT)

# --- Create DataFrame ---
data = []

try:
    while True:
        line = ser.readline().decode('utf-8').strip()
        if line:
            print(line)
            
            # Example line: DIST:25 cm, RAIN:550, LIGHT:Bright
            parts = line.replace(" cm", "").split(',')
            record = {}
            for part in parts:
                if ':' in part:
                    key, value = part.split(':', 1)
                    record[key.strip()] = value.strip()
            
            if record:
                data.append(record)
                
                # Save every 10 readings
                if len(data) % 10 == 0:
                    df = pd.DataFrame(data)
                    df.to_csv(OUTPUT_FILE, index=False)
                    print(f"💾 Saved {len(data)} records to {OUTPUT_FILE}")
        
except KeyboardInterrupt:
    print("\n🛑 Stopped by user.")
    ser.close()
