# 🧱 Concrete Compressive Strength Predictor — Project Breakdown

**Course Project | Machine Learning with Python**
**Libraries used:** `pandas` · `numpy` · `matplotlib` · `scikit-learn` · `joblib`

---

## 🎯 Project Objective

To build a supervised machine learning model that predicts the **compressive strength of concrete** (measured in MPa — MegaPascals) based on the mix composition and curing age. The goal is to demonstrate an end-to-end ML pipeline: data loading, exploratory analysis, preprocessing, model training, evaluation, and deployment for reuse.

---

## 📂 Project Structure

```
ML Project/
├── concrete_data.csv           ← Dataset (1030 samples, 9 columns)
├── model.py                    ← Full training pipeline
├── predict.py                  ← Prediction script for end users
├── model/
│   ├── rf_model.joblib         ← Trained Random Forest model
│   ├── scaler.joblib           ← Fitted StandardScaler
│   └── feature_names.joblib    ← Saved feature column list
└── plots/
    ├── strength_distribution.png
    ├── correlation_heatmap.png
    └── actual_vs_predicted.png
```

---

## 📊 Dataset

- **Source:** UCI Machine Learning Repository — Concrete Compressive Strength Data Set *(I-Cheng Yeh, 1998)*
- **Samples:** 1,030 concrete mix records
- **Features (8 inputs):**

| Column | Description | Unit |
|---|---|---|
| `cement` | Cement component | kg/m³ |
| `slag` | Blast furnace slag | kg/m³ |
| `fly_ash` | Fly ash | kg/m³ |
| `water` | Water content | kg/m³ |
| `superplasticizer` | Chemical additive | kg/m³ |
| `coarse_aggregate` | Coarse aggregate (gravel) | kg/m³ |
| `fine_aggregate` | Fine aggregate (sand) | kg/m³ |
| `age` | Curing age | days |

- **Target (output):** `strength` — Compressive strength in MPa

---

## 🔧 Build Walkthrough (Step by Step)

### Step 1 — Data Loading

```python
import pandas as pd
df = pd.read_csv("concrete_data.csv")
print(df.shape)       # (1030, 9)
print(df.describe())  # summary statistics
```

The dataset is loaded into a **DataFrame** using pandas. `df.shape` confirms 1030 rows and 9 columns. `df.describe()` gives us the mean, min, max, and standard deviation for each column — a first sanity check.

---

### Step 2 — Exploratory Data Analysis (EDA)

**Plot 1 — Strength Distribution:**
```python
import matplotlib.pyplot as plt
plt.hist(df["strength"], bins=30, color="steelblue")
plt.axvline(df["strength"].mean(), color="red", linestyle="--")
```
Reveals how strength values are distributed across the dataset (roughly bell-shaped, centered ~35 MPa).

**Plot 2 — Correlation Heatmap:**
```python
corr = df.corr()
# Plotted manually using matplotlib's imshow()
```
Using `numpy` correlation and `matplotlib.imshow()`, we build a heatmap showing which features are most related to strength. Key finding: **cement** and **age** have the highest positive correlation with strength; **water** has the highest negative correlation.

---

### Step 3 — Preprocessing

```python
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

X = df[feature_cols].values   # 8 feature columns → numpy array
y = df["strength"].values     # target column

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)

scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test  = scaler.transform(X_test)
```

- **80/20 split** — 824 samples for training, 206 for testing
- **StandardScaler** — transforms each feature to mean=0 and standard deviation=1, so no single feature dominates due to scale differences
- `random_state=42` ensures reproducibility

---

### Step 4 — Model Training

```python
from sklearn.ensemble import RandomForestRegressor

model = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)
```

**Why Random Forest?**
- An ensemble of 200 decision trees, each trained on a random subset of data
- Each tree learns a slightly different pattern; their average prediction is more accurate and robust than any single tree
- Handles non-linear relationships well (concrete strength is not a simple linear function of ingredients)
- `n_jobs=-1` uses all available CPU cores for speed

---

### Step 5 — Model Evaluation

```python
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import numpy as np

y_pred = model.predict(X_test)

r2   = r2_score(y_test, y_pred)
mae  = mean_absolute_error(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
```

| Metric | Meaning |
|---|---|
| **R² Score** | Proportion of variance explained by the model (1.0 = perfect) |
| **MAE** | Average absolute prediction error in MPa |
| **RMSE** | Penalises large errors more heavily than MAE |

**Plot 3 — Actual vs Predicted scatter:**
Points clustered along the diagonal red line indicate accurate predictions.

**Feature Importance chart** shows which ingredients the model found most informative.

---

### Step 6 — Saving the Model

```python
import joblib
joblib.dump(model,  "model/rf_model.joblib")
joblib.dump(scaler, "model/scaler.joblib")
```

`joblib` serialises the trained model and scaler objects to disk. When `predict.py` runs, it loads these files so the model never needs to be re-trained. The scaler must also be saved and reloaded — if we used a fresh scaler on new data, predictions would be wrong.

---

### Step 7 — Prediction Script

```python
# predict.py (simplified)
model  = joblib.load("model/rf_model.joblib")
scaler = joblib.load("model/scaler.joblib")

input_values = np.array([[cement, slag, fly_ash, water,
                           superplasticizer, coarse_agg, fine_agg, age]])
input_scaled = scaler.transform(input_values)
print(model.predict(input_scaled)[0])
```

The user edits the input values at the top of the file and runs it. The input is scaled using the **same scaler** fitted during training, then passed to the model for prediction.

---

## 👥 Credit & Contribution

Each team member owned a specific, clearly defined part of the project:

---

### 1. Nnamdi-Ebilah Emmanuel Chimela — *Dataset Acquisition & Exploratory Data Analysis*

Emmanuel sourced the dataset from the UCI Machine Learning Repository. He wrote the pandas loading code (`pd.read_csv`), ran `df.describe()` to profile the data, and checked for missing values. He also designed and produced the **strength distribution histogram** using `matplotlib`, including the mean reference line, which gave the team its first statistical insight into the target variable.

---

### 2. Nwachi-Nobert Albert Chisom — *Data Preprocessing & Feature Scaling*

Albert handled all preprocessing in `model.py`. He separated the features (`X`) from the target (`y`) using pandas column selection, defined the 80/20 train-test split using `sklearn.model_selection.train_test_split` with `random_state=42` for reproducibility, and applied `StandardScaler` from `sklearn.preprocessing` — fitting it on training data only and transforming both train and test sets. He also identified the correct order: fit on train, transform both, so there is no data leakage.

---

### 3. Obi David Chinecherem — *Model Selection & Training*

David researched and selected the `RandomForestRegressor` from `sklearn.ensemble` as the most appropriate model for this regression task. He configured the hyperparameters (`n_estimators=200`, `max_depth=None`, `random_state=42`, `n_jobs=-1`), wrote the `.fit(X_train, y_train)` training call, and documented why a Random Forest was chosen over linear regression — specifically its ability to capture non-linear interactions between concrete ingredients.

---

### 4. Odewunmi Ayanfeoluwa — *Model Evaluation & Metrics*

Ayanfeoluwa wrote all evaluation logic in `model.py`. She called `model.predict(X_test)` to generate test predictions, then computed R², MAE, and RMSE using `sklearn.metrics` functions and `numpy.sqrt`. She formatted the terminal output table so results display clearly. She also produced the **Actual vs Predicted scatter plot** using `matplotlib`, including the ideal diagonal reference line and annotations showing all three metrics in the chart title.

---

### 5. Ogbolu Chietomgi Ifeoma Esther — *Model Serialization (Save & Load)*

Ifeoma implemented the saving and loading of model artifacts using `joblib`. She saved three files: `rf_model.joblib` (the trained model), `scaler.joblib` (the fitted scaler), and `feature_names.joblib` (the list of input column names). She also wrote the loading code in `predict.py`, wrapped it in a `try/except FileNotFoundError` block, and added a helpful error message directing users to run `model.py` first if the saved files are missing.

---

### 6. Oguadinma Kobichukwura — *Correlation Heatmap (EDA Visualisation)*

Kobichukwura built the correlation heatmap entirely with `matplotlib` and `numpy` — without using seaborn. He called `.corr()` on the DataFrame to generate the correlation matrix, used `matplotlib.pyplot.imshow()` with the `coolwarm` colormap to render the matrix as an image, added a colorbar, labeled all axes with feature names (rotated for readability), and annotated every cell with the numeric correlation value using nested `ax.text()` loops.

---

### 7. Ogunade Ibukunoluwa Solomon — *Feature Importance Visualisation*

Solomon extracted the `feature_importances_` attribute from the trained `RandomForestRegressor` and produced the **Feature Importance bar chart**. He sorted features in descending order of importance using `numpy.argsort`, plotted them with `matplotlib.pyplot.bar()`, added numeric annotations above each bar, and styled the chart consistently with the project's visual theme. This chart helps users understand which mix ingredients have the most influence on predicted strength.

---

### 8. Ojo Inioluwa Joel — *Prediction Script (predict.py)*

Joel wrote the entire `predict.py` script. He structured it so users only edit a clearly marked block of input variables at the top. He wrote the input array construction using `numpy`, the `scaler.transform()` call to scale new inputs using the same scaler from training, and the `model.predict()` call. He also added the classification logic (Low / Normal / High / Very High Strength) using conditional thresholds, and formatted the terminal output to be readable and informative for a non-technical user.

---

### 9. Okafor Chikamso Praise — *Documentation & Project Structure*

Chikamso organised the entire project directory (separating `model/` and `plots/` folders using `os.makedirs`), wrote the `USER_GUIDE.md` covering installation, training, usage, input ranges, and plot interpretation. She also wrote this `PROJECT_BREAKDOWN.md`, documenting every step of the pipeline with code snippets and plain-English explanations. She ensured all scripts used `os.path.abspath(__file__)` for portable file paths that work on any machine.

---

## 🧠 Key Concepts Used

| Concept | Where used | sklearn / library |
|---|---|---|
| DataFrame loading | `model.py` Step 1 | `pandas.read_csv` |
| Descriptive statistics | `model.py` Step 2 | `DataFrame.describe()` |
| Correlation matrix | `model.py` Step 2 | `DataFrame.corr()` + `numpy` |
| Train-test split | `model.py` Step 3 | `sklearn.model_selection.train_test_split` |
| Feature scaling | `model.py` Step 3 | `sklearn.preprocessing.StandardScaler` |
| Ensemble model | `model.py` Step 4 | `sklearn.ensemble.RandomForestRegressor` |
| Regression metrics | `model.py` Step 5 | `sklearn.metrics` + `numpy.sqrt` |
| Model persistence | `model.py` Step 6 | `joblib.dump` / `joblib.load` |
| New-data prediction | `predict.py` | `model.predict` |
| Visualisation | throughout | `matplotlib.pyplot` |

---

*Built with Python 3 · pandas · NumPy · Matplotlib · scikit-learn*
