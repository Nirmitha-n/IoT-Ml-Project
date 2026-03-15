import streamlit as st
st.set_page_config(page_title="Accident Risk Live Dashboard", layout="wide")

import pandas as pd
import joblib
import serial
import time
import numpy as np
import warnings
warnings.filterwarnings("ignore")

# ----------------------------------------
# Load ML Model
# ----------------------------------------
model = joblib.load("risk_model.pkl")

# ----------------------------------------
# Connect to Arduino
# ----------------------------------------
st.sidebar.header("🔌 Connection Status")

try:
    ser = serial.Serial('COM5', 9600, timeout=1)
    time.sleep(2)
    st.sidebar.success("✅ Arduino Connected")
except:
    ser = None
    st.sidebar.error("❌ Arduino Not Connected")

# ----------------------------------------
# Title
# ----------------------------------------
st.title("🚗 Real-Time Accident Risk Prediction Dashboard")

data = pd.DataFrame(columns=["Front_Distance", "Rear_Distance", "Rain", "Light", "Risk"])

# Risk color display
def get_color(risk):
    return (
        "🟢 LOW" if risk == "LOW" else
        "🟡 MEDIUM" if risk == "MEDIUM" else
        "🔴 HIGH"
    )


# ----------------------------------------
# Corrected Rule-Based Logic
# ----------------------------------------
def rule_based_risk(front, rear, rain, light):
    # Light Sensor: 1 = DARK, 0 = BRIGHT
    # Rain Sensor: lower = more rain

    # -------- HIGH RISK --------
    if front < 20 or rear < 20:
        return "HIGH"                     # Very close obstacle
    if rain < 400 and light == 1:
        return "HIGH"                     # Heavy rain + dark

    # -------- MEDIUM RISK --------
    if 20 <= front < 50 or 20 <= rear < 50:
        return "MEDIUM"                   # Moderate obstacle distance
    if rain < 800 or light == 1:
        return "MEDIUM"                   # Light rain OR dark

    # -------- LOW RISK --------
    return "LOW"


# ----------------------------------------
# Live Loop
# ----------------------------------------
placeholder = st.empty()

while True:
    if ser:
        try:
            line = ser.readline().decode().strip()
            if line:
                parts = line.split(",")
                if len(parts) == 4:
                    front, rear, rain, light = map(float, parts)

                    # ML Prediction
                    X_live = np.array([[front, rear, rain, light]])
                    pred = model.predict(X_live)[0]
                    pred_map = {1: "LOW", 2: "MEDIUM", 3: "HIGH", 4: "HIGH"}
                    model_risk = pred_map.get(pred, "LOW")

                    # Rule-based Prediction
                    rule_risk = rule_based_risk(front, rear, rain, light)

                    # Final Risk = highest of both
                    risk_order = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}
                    risk = model_risk if risk_order[model_risk] > risk_order[rule_risk] else rule_risk

                    # Store Data
                    new_row = {
                        "Front_Distance": front,
                        "Rear_Distance": rear,
                        "Rain": rain,
                        "Light": light,
                        "Risk": risk
                    }
                    data = pd.concat([data, pd.DataFrame([new_row])], ignore_index=True)

                    # -----------------------------------
                    # Dashboard UI
                    # -----------------------------------
                    with placeholder.container():
                        col1, col2 = st.columns(2)

                        with col1:
                            st.subheader("📟 Live Sensor Values")
                            st.metric("Front Distance (cm)", f"{front:.2f}")
                            st.metric("Rear Distance (cm)", f"{rear:.2f}")
                            st.metric("Rain Sensor Value", f"{rain:.2f}")
                            st.metric("Light Sensor", "Bright 🌞" if light == 0 else "Dark 🌑")

                        with col2:
                            st.subheader("🚦 Predicted Risk Level")
                            st.markdown(
                                f"""
                                <h2 style="
                                    color:white;
                                    background-color:{'#28a745' if risk=='LOW' else '#ffc107' if risk=='MEDIUM' else '#dc3545'};
                                    text-align:center;
                                    border-radius:10px;
                                    padding:15px;">
                                    {get_color(risk)}
                                </h2>
                                """,
                                unsafe_allow_html=True,
                            )

                        st.subheader("📈 Recent Sensor Data (Last 50)")
                        st.line_chart(data[["Front_Distance", "Rear_Distance", "Rain"]].tail(50))

                    time.sleep(1)

        except Exception as e:
            st.error(f"Error: {e}")

    else:
        st.warning("Waiting for Arduino connection…")
        time.sleep(3)
