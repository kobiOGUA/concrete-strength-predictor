# 🧱 Concrete Compressive Strength Predictor — Project Breakdown

**Course Project | Machine Learning with Python**
**Libraries used:** `pandas` · `numpy` · `matplotlib` · `scikit-learn` · `joblib` · `streamlit`

---

## 🎯 Project Objective

Build a supervised machine learning model to predict the **compressive strength of concrete** (MPa) from mix composition, and deploy it as a usable live web application.

---

## 📂 Project Structure

```
ML Project/
├── app.py                      ← Streamlit web application (GUI + deployment)
├── model.py                    ← Full training pipeline
├── predict.py                  ← Command-line prediction script
├── concrete_data.csv           ← Dataset (1030 samples, 9 columns)
├── requirements.txt            ← Dependencies for Streamlit Cloud deployment
├── model/
│   ├── rf_model.joblib         ← Trained Random Forest model
│   ├── scaler.joblib           ← Fitted StandardScaler
│   └── feature_names.joblib
└── plots/
    ├── strength_distribution.png
    ├── correlation_heatmap.png
    ├── actual_vs_predicted.png
    └── feature_importance.png
```

---

## 📊 Dataset

- **Source:** UCI Machine Learning Repository — Concrete Compressive Strength (I-Cheng Yeh, 1998)
- **Samples:** 1,030 | **Features:** 8 | **Target:** compressive strength (MPa)

| Column | Description | Unit |
|---|---|---|
| `cement` | Cement component | kg/m³ |
| `slag` | Blast furnace slag | kg/m³ |
| `fly_ash` | Fly ash | kg/m³ |
| `water` | Water content | kg/m³ |
| `superplasticizer` | Chemical admixture | kg/m³ |
| `coarse_aggregate` | Gravel / crushed stone | kg/m³ |
| `fine_aggregate` | Sand | kg/m³ |
| `age` | Curing age | days |

---

## 🔧 Build Walkthrough

### Step 1 — Data Loading (pandas)
```python
df = pd.read_csv("concrete_data.csv")
print(df.shape)       # (1030, 9)
print(df.describe())  # statistical summary
```

### Step 2 — EDA (matplotlib + numpy)
- **Histogram**: distribution of strength values
- **Heatmap**: correlation matrix using `df.corr()` + `ax.imshow(cmap='coolwarm')`
- Key insight: cement and age correlate positively with strength; water correlates negatively

### Step 3 — Preprocessing (sklearn)
```python
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)
scaler  = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test  = scaler.transform(X_test)
```
- 80/20 split (824 train, 206 test)
- StandardScaler: mean=0, std=1 — prevents scale dominance
- Scaler fit on training data only (no data leakage)

### Step 4 — Training (sklearn RandomForestRegressor)
```python
model = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)
```
200 decision trees, averaged prediction, handles non-linear relationships.

### Step 5 — Evaluation (sklearn metrics)
```python
r2   = r2_score(y_test, y_pred)                    # 0.8820
mae  = mean_absolute_error(y_test, y_pred)          # 3.63 MPa
rmse = np.sqrt(mean_squared_error(y_test, y_pred))  # 4.55 MPa
```

### Step 6 — Saving (joblib)
```python
joblib.dump(model,  "model/rf_model.joblib")
joblib.dump(scaler, "model/scaler.joblib")
```

### Step 7 — CLI Prediction (predict.py)
User edits input values at top → `python predict.py` → prints MPa + grade

### Step 8 — Web App (Streamlit — app.py)
```python
import streamlit as st
model  = joblib.load("model/rf_model.joblib")
scaler = joblib.load("model/scaler.joblib")

# User inputs via number_input widgets
# On button click:
prediction = model.predict(scaler.transform(input_arr))[0]
st.markdown(f"Predicted Strength: {prediction:.2f} MPa")
```
Deployed to Streamlit Community Cloud via GitHub integration. No server management needed.

---

## 🌐 Deployment

The app is deployed publicly via **Streamlit Community Cloud**:
- Connects directly to the GitHub repository
- Auto-rebuilds on every push to `main`
- Free hosting, no configuration required
- URL: `https://concrete-strength-predictor.streamlit.app`

**To deploy your own fork:**
1. Fork the repo on GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Sign in with GitHub → New app → select repo → set `app.py` as main file → Deploy

---

## 👥 Credit & Contribution

### 1. Nnamdi-Ebilah Emmanuel Chimela — *Dataset Acquisition & EDA*
Sourced the UCI dataset, loaded it with `pd.read_csv()`, ran `df.describe()` and missing-value checks, and produced the **strength distribution histogram** using `matplotlib` with a mean reference line.

---

### 2. Nwachi-Nobert Albert Chisom — *Data Preprocessing & Feature Scaling*
Implemented the 80/20 train-test split with `train_test_split(random_state=42)`, applied `StandardScaler` (fit on training only), and enforced the no-leakage rule across both scripts.

---

### 3. Obi David Chinecherem — *Model Selection & Training*
Researched and selected `RandomForestRegressor`, configured hyperparameters (`n_estimators=200`, `random_state=42`, `n_jobs=-1`), called `.fit(X_train, y_train)`, and documented why Random Forest was chosen over linear regression.

---

### 4. Odewunmi Ayanfeoluwa — *Model Evaluation & Metrics*
Computed R², MAE, and RMSE using `sklearn.metrics` and `numpy.sqrt`, formatted the terminal results table, and produced the **Actual vs Predicted scatter plot** with the ideal diagonal reference line.

---

### 5. Ogbolu Chietomgi Ifeoma Esther — *Model Serialization (Save & Load)*
Saved model, scaler, and feature names with `joblib.dump()`, wrote loading code with `try/except FileNotFoundError` in `predict.py`, ensuring a helpful error message guides users to run `model.py` first.

---

### 6. Oguadinma Kobichukwura — *Correlation Heatmap & Web App (app.py)*
Built the correlation heatmap using `matplotlib.imshow(cmap='coolwarm')` with cell annotations. Also built the full **Streamlit web application** (`app.py`): page layout, CSS styling, number input widgets, prediction logic, strength gauge chart, and feature importance bar chart rendered live for each prediction.

---

### 7. Ogunade Ibukunoluwa Solomon — *Feature Importance Visualisation*
Extracted `model.feature_importances_`, sorted with `numpy.argsort`, produced the **feature importance bar chart** with per-bar numeric annotations and consistent styling.

---

### 8. Ojo Inioluwa Joel — *Prediction Script (predict.py)*
Wrote the full `predict.py` script: clearly labelled user-editable input section, `numpy` input array construction, `scaler.transform()` call, `model.predict()` call, and strength classification logic with formatted terminal output.

---

### 9. Okafor Chikamso Praise — *Documentation, Deployment & Project Structure*
Organised directory structure with `os.makedirs()`, used portable `os.path.abspath(__file__)` paths, wrote `requirements.txt` for Streamlit Cloud, configured the GitHub repository and deployment, and authored `USER_GUIDE.md` and this `PROJECT_BREAKDOWN.md`.

---

## 🧠 Key Concepts Used

| Concept | Tool/Library |
|---|---|
| DataFrame loading | `pandas.read_csv` |
| Descriptive statistics | `DataFrame.describe()` |
| Correlation matrix | `DataFrame.corr()` + `numpy` |
| Train-test split | `sklearn.model_selection.train_test_split` |
| Feature scaling | `sklearn.preprocessing.StandardScaler` |
| Ensemble model | `sklearn.ensemble.RandomForestRegressor` |
| Regression metrics | `sklearn.metrics` + `numpy.sqrt` |
| Model persistence | `joblib.dump` / `joblib.load` |
| New-data prediction | `model.predict` |
| Visualisation | `matplotlib.pyplot` |
| Web GUI & deployment | `streamlit` |

---

*Built with Python 3 · pandas · NumPy · Matplotlib · scikit-learn · Streamlit*
