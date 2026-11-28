# =============================================================================
# Concrete Compressive Strength Predictor — Training Pipeline
# =============================================================================
# Libraries: pandas, numpy, matplotlib, sklearn
# Dataset  : concrete_data.csv (1030 samples, 8 features)
# =============================================================================

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')          # non-interactive backend (safe for all systems)
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.preprocessing   import StandardScaler
from sklearn.ensemble        import RandomForestRegressor
from sklearn.metrics         import mean_absolute_error, mean_squared_error, r2_score
from sklearn.inspection      import permutation_importance
import joblib

# ------------------------------------------------------------------
# 0. Paths
# ------------------------------------------------------------------
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
DATA_PATH  = os.path.join(BASE_DIR, "concrete_data.csv")
MODEL_DIR  = os.path.join(BASE_DIR, "model")
PLOTS_DIR  = os.path.join(BASE_DIR, "plots")

os.makedirs(MODEL_DIR,  exist_ok=True)
os.makedirs(PLOTS_DIR,  exist_ok=True)

# ------------------------------------------------------------------
# 1. Load Data  (pandas)
# ------------------------------------------------------------------
print("=" * 60)
print("  CONCRETE COMPRESSIVE STRENGTH PREDICTOR")
print("=" * 60)
print("\n[1] Loading dataset ...")

df = pd.read_csv(DATA_PATH)
print(f"    Shape : {df.shape}")
print(f"    Columns: {list(df.columns)}")
print("\n--- First 5 rows ---")
print(df.head())
print("\n--- Basic statistics ---")
print(df.describe().round(2))

# ------------------------------------------------------------------
# 2. Exploratory Data Analysis  (matplotlib + numpy)
# ------------------------------------------------------------------
print("\n[2] Running EDA ...")

# 2a. Distribution of target variable
fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(df["strength"], bins=30, color="steelblue", edgecolor="white")
ax.set_title("Distribution of Concrete Compressive Strength", fontsize=14)
ax.set_xlabel("Strength (MPa)")
ax.set_ylabel("Frequency")
ax.axvline(df["strength"].mean(), color="red", linestyle="--",
           label=f"Mean = {df['strength'].mean():.1f} MPa")
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(PLOTS_DIR, "strength_distribution.png"), dpi=120)
plt.close()
print("    Saved → plots/strength_distribution.png")

# 2b. Correlation heatmap (manual with matplotlib + numpy)
feature_cols = ["cement","slag","fly_ash","water","superplasticizer",
                "coarse_aggregate","fine_aggregate","age"]
corr = df[feature_cols + ["strength"]].corr().round(2)

fig, ax = plt.subplots(figsize=(9, 7))
cols = feature_cols + ["strength"]
n    = len(cols)
mat  = corr.values
im   = ax.imshow(mat, cmap="coolwarm", vmin=-1, vmax=1)
plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
ax.set_xticks(range(n)); ax.set_yticks(range(n))
ax.set_xticklabels(cols, rotation=45, ha="right", fontsize=9)
ax.set_yticklabels(cols, fontsize=9)
for i in range(n):
    for j in range(n):
        ax.text(j, i, f"{mat[i,j]:.2f}", ha="center", va="center",
                fontsize=7, color="black")
ax.set_title("Feature Correlation Heatmap", fontsize=14)
plt.tight_layout()
plt.savefig(os.path.join(PLOTS_DIR, "correlation_heatmap.png"), dpi=120)
plt.close()
print("    Saved → plots/correlation_heatmap.png")

# ------------------------------------------------------------------
# 3. Preprocessing  (sklearn)
# ------------------------------------------------------------------
print("\n[3] Preprocessing ...")

X = df[feature_cols].values
y = df["strength"].values

# Check for missing values
missing = df[feature_cols + ["strength"]].isnull().sum().sum()
print(f"    Missing values: {missing}")

# Train / test split  (80 / 20)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42)
print(f"    Train samples : {X_train.shape[0]}")
print(f"    Test  samples : {X_test.shape[0]}")

# Feature scaling
scaler  = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test  = scaler.transform(X_test)
print("    Features scaled with StandardScaler.")

# ------------------------------------------------------------------
# 4. Model Training  (sklearn RandomForestRegressor)
# ------------------------------------------------------------------
print("\n[4] Training RandomForestRegressor ...")

model = RandomForestRegressor(
    n_estimators=200,    # 200 decision trees
    max_depth=None,      # trees grow until pure
    random_state=42,
    n_jobs=-1            # use all CPU cores
)
model.fit(X_train, y_train)
print("    Training complete.")

# ------------------------------------------------------------------
# 5. Evaluation  (sklearn metrics + matplotlib)
# ------------------------------------------------------------------
print("\n[5] Evaluating model ...")

y_pred = model.predict(X_test)

mae  = mean_absolute_error(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2   = r2_score(y_test, y_pred)

print(f"\n    {'Metric':<30} {'Value':>10}")
print(f"    {'-'*40}")
print(f"    {'R² Score (accuracy)':<30} {r2:>10.4f}")
print(f"    {'Mean Absolute Error (MAE)':<30} {mae:>10.4f} MPa")
print(f"    {'Root Mean Squared Error (RMSE)':<30} {rmse:>10.4f} MPa")

# 5a. Predicted vs Actual scatter plot
fig, ax = plt.subplots(figsize=(7, 6))
ax.scatter(y_test, y_pred, alpha=0.6, color="steelblue", edgecolors="white", s=50)
min_v, max_v = y_test.min() - 2, y_test.max() + 2
ax.plot([min_v, max_v], [min_v, max_v], "r--", linewidth=1.5, label="Perfect prediction")
ax.set_xlabel("Actual Strength (MPa)",    fontsize=12)
ax.set_ylabel("Predicted Strength (MPa)", fontsize=12)
ax.set_title(f"Actual vs Predicted Strength\n"
             f"R² = {r2:.4f}  |  MAE = {mae:.2f} MPa  |  RMSE = {rmse:.2f} MPa",
             fontsize=11)
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(PLOTS_DIR, "actual_vs_predicted.png"), dpi=120)
plt.close()
print("    Saved → plots/actual_vs_predicted.png")

# 5b. Feature importance bar chart
importances = model.feature_importances_
indices     = np.argsort(importances)[::-1]
sorted_names = [feature_cols[i] for i in indices]
sorted_imps  = importances[indices]

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(range(len(sorted_names)), sorted_imps, color="steelblue", edgecolor="white")
ax.set_xticks(range(len(sorted_names)))
ax.set_xticklabels(sorted_names, rotation=30, ha="right", fontsize=10)
ax.set_ylabel("Importance Score")
ax.set_title("Feature Importance (RandomForest)", fontsize=14)
for bar, val in zip(bars, sorted_imps):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.002,
            f"{val:.3f}", ha="center", va="bottom", fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(PLOTS_DIR, "feature_importance.png"), dpi=120)
plt.close()
print("    Saved → plots/feature_importance.png")

# ------------------------------------------------------------------
# 6. Save Model  (joblib)
# ------------------------------------------------------------------
print("\n[6] Saving model and scaler ...")

joblib.dump(model,  os.path.join(MODEL_DIR, "rf_model.joblib"))
joblib.dump(scaler, os.path.join(MODEL_DIR, "scaler.joblib"))
joblib.dump(feature_cols, os.path.join(MODEL_DIR, "feature_names.joblib"))

print("    Saved → model/rf_model.joblib")
print("    Saved → model/scaler.joblib")
print("    Saved → model/feature_names.joblib")

print("\n" + "=" * 60)
print("  ALL DONE! Model is ready. Run predict.py to make predictions.")
print("=" * 60)
