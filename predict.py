# =============================================================================
# Concrete Compressive Strength Predictor — Prediction Script
# =============================================================================
# HOW TO USE:
#   1. Run model.py FIRST to train and save the model.
#   2. Edit the values in the "YOUR INPUT" section below.
#   3. Run this file:  python predict.py
#   4. Read your predicted strength printed in the terminal.
# =============================================================================

import os
import numpy as np
import joblib

# ------------------------------------------------------------------
# EDIT YOUR INPUT VALUES HERE
# ------------------------------------------------------------------

cement             = 300.0   # kg/m³  (typical range: 100 – 540)
slag               = 50.0    # kg/m³  (typical range:   0 – 360)
fly_ash            = 100.0   # kg/m³  (typical range:   0 – 200)
water              = 180.0   # kg/m³  (typical range: 120 – 250)
superplasticizer   = 10.0    # kg/m³  (typical range:   0 –  32)
coarse_aggregate   = 970.0   # kg/m³  (typical range: 800 – 1145)
fine_aggregate     = 780.0   # kg/m³  (typical range: 594 –  993)
age                = 28      # days   (typical values: 1,3,7,14,28,56,90,180,270,365)

# ------------------------------------------------------------------
# DO NOT EDIT BELOW THIS LINE
# ------------------------------------------------------------------

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR  = os.path.join(BASE_DIR, "model")

# Load saved model and scaler
try:
    model         = joblib.load(os.path.join(MODEL_DIR, "rf_model.joblib"))
    scaler        = joblib.load(os.path.join(MODEL_DIR, "scaler.joblib"))
    feature_names = joblib.load(os.path.join(MODEL_DIR, "feature_names.joblib"))
except FileNotFoundError:
    print("\n[ERROR] Model files not found.")
    print("        Please run  model.py  first to train and save the model.\n")
    raise SystemExit(1)

# Build input array
input_values = np.array([[
    cement, slag, fly_ash, water,
    superplasticizer, coarse_aggregate, fine_aggregate, age
]])

# Scale the input using the same scaler used during training
input_scaled = scaler.transform(input_values)

# Predict
predicted_strength = model.predict(input_scaled)[0]

# ------------------------------------------------------------------
# Display result
# ------------------------------------------------------------------
print("\n" + "=" * 55)
print("   CONCRETE COMPRESSIVE STRENGTH PREDICTOR")
print("=" * 55)
print("\n  Input Summary:")
print(f"    {'Cement':<25} {cement:>8.1f}  kg/m³")
print(f"    {'Slag':<25} {slag:>8.1f}  kg/m³")
print(f"    {'Fly Ash':<25} {fly_ash:>8.1f}  kg/m³")
print(f"    {'Water':<25} {water:>8.1f}  kg/m³")
print(f"    {'Superplasticizer':<25} {superplasticizer:>8.1f}  kg/m³")
print(f"    {'Coarse Aggregate':<25} {coarse_aggregate:>8.1f}  kg/m³")
print(f"    {'Fine Aggregate':<25} {fine_aggregate:>8.1f}  kg/m³")
print(f"    {'Age':<25} {age:>8}  days")
print()
print(f"  ► Predicted Compressive Strength: {predicted_strength:.2f} MPa")
print()

# Rough strength classification
if predicted_strength < 20:
    grade = "Low Strength (< 20 MPa)  — not suitable for structural use"
elif predicted_strength < 40:
    grade = "Normal Strength (20–40 MPa) — suitable for general construction"
elif predicted_strength < 60:
    grade = "High Strength (40–60 MPa)  — suitable for heavy structures"
else:
    grade = "Very High Strength (> 60 MPa) — specialized structural use"

print(f"  ► Classification: {grade}")
print("=" * 55)
print()
