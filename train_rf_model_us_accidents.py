import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

np.random.seed(42)
n = 3000

# Simulated sensor values
front = np.random.randint(5, 300, n)
rear = np.random.randint(5, 300, n)
rain = np.random.randint(0, 1023, n)
light = np.random.randint(0, 2, n)   # 0 = bright, 1 = dark

risk = []

for f, r, rv, lv in zip(front, rear, rain, light):

    # ---- MATCH ARDUINO CODE ----
    if rv < 800 and lv == 1:
        level = "High"   # RED
    elif f < 20 or r < 20:
        level = "Medium" # YELLOW
    else:
        level = "Low"    # GREEN

    risk.append(level)

df = pd.DataFrame({
    "Front_Distance": front,
    "Rear_Distance": rear,
    "Rain_Value": rain,
    "Light_Value": light,
    "Risk_Level": risk
})

# Encode
df["Risk_Level"] = df["Risk_Level"].map({"Low": 0, "Medium": 1, "High": 2})

# Train model
X = df[["Front_Distance", "Rear_Distance", "Rain_Value", "Light_Value"]]
y = df["Risk_Level"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = RandomForestClassifier(n_estimators=200)
model.fit(X_train, y_train)

print("Accuracy:", accuracy_score(y_test, model.predict(X_test)))
print(classification_report(y_test, model.predict(X_test)))

joblib.dump(model, "risk_model.pkl")
print("Model saved as risk_model.pkl")
