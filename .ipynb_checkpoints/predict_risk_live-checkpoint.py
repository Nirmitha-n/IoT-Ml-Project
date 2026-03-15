import serial
import joblib
import time
import numpy as np

# --- Step 1: Load the trained ML model ---
try:
    model = joblib.load("risk_model.pkl")
    print("✅ Model loaded successfully.")
except:
    print("❌ Could not load model. Make sure 'risk_model.pkl' is in this folder.")
    exit()

# --- Step 2: Connect to Arduino ---
try:
    arduino = serial.Serial('COM5', 9600, timeout=1)
    time.sleep(2)
    print("🔌 Connected to Arduino on COM3.")
except:
    print("❌ Could not connect to Arduino. Check port number and try again.")
    exit()

# --- Step 3: Start reading live data ---
print("\n📡 Reading live data...\n")

while True:
    try:
        line = arduino.readline().decode('utf-8').strip()

        # Example Arduino output: 120,95,450,1
        if line:
            print("Raw Data →", line)

            parts = line.split(',')
            if len(parts) == 4:
                front = float(parts[0])
                rear = float(parts[1])
                rain = float(parts[2])
                light = float(parts[3])

                # --- Step 4: Predict using ML model ---
                # --- Step 4: Predict using ML model ---
                input_data = np.array([[front, rear, rain, light]])
                pred = int(model.predict(input_data)[0])  # ensure int

                # Correct mapping based on training
                if pred == 0:
                    risk_label = "LOW"
                elif pred == 1:
                    risk_label = "MEDIUM"
                elif pred == 2:_risk
                    risk_label = "HIGH"
                else:
                    risk_label = "UNKNOWN"


                print(f"🚦 Predicted Risk Level → {risk_label}\n")

            else:
                print("⚠️ Invalid data format. Expecting 4 values separated by commas.\n")

        time.sleep(1)

    except KeyboardInterrupt:
        print("\n🛑 Stopped by user.")
        break

arduino.close()
