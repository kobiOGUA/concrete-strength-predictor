# 🏗️ Concrete Compressive Strength Predictor — User Guide

A machine learning tool that predicts the compressive strength of a concrete mix (in MPa) based on its ingredients and curing age. Available as a **live web app** and as a local Python script.

---

## 🌐 Live Web App (Recommended)

The easiest way to use the predictor — no installation needed.

> **URL:** `https://concrete-strength-predictor.streamlit.app`
> *(Link goes live after deployment via Streamlit Community Cloud)*

1. Open the URL in any browser
2. Enter your concrete mix values using the input fields
3. Click **"Predict Compressive Strength"**
4. Read the result — MPa value, strength classification, and feature importance chart

---

## 📁 Project Files

```
ML Project/
├── app.py                  ← Streamlit web app (the GUI)
├── model.py                ← Training pipeline (run once to train)
├── predict.py              ← Simple command-line predictor
├── concrete_data.csv       ← Dataset (1030 samples)
├── requirements.txt        ← Library list for deployment
├── model/                  ← Saved model files
│   ├── rf_model.joblib
│   ├── scaler.joblib
│   └── feature_names.joblib
└── plots/                  ← Generated charts
```

---

## ⚙️ Local Setup (Run on Your Computer)

### Step 1 — Install libraries

```bash
pip install pandas numpy matplotlib scikit-learn joblib streamlit
```

### Step 2 — Train the model (once only)

```bash
python model.py
```

This generates the saved model files in `model/` and charts in `plots/`.

### Step 3A — Run the web app locally

```bash
streamlit run app.py
```

Your browser will open automatically at `http://localhost:8501`. Use the sliders and inputs to enter a mix and click **Predict**.

### Step 3B — Or use the command-line predictor

Open `predict.py`, edit the ingredient values at the top, then:

```bash
python predict.py
```

---

## 📊 Understanding the Inputs

| Input | Unit | Typical Range | What it is |
|---|---|---|---|
| Cement | kg/m³ | 100 – 540 | Main binding ingredient |
| Slag | kg/m³ | 0 – 360 | Industrial by-product, improves strength |
| Fly Ash | kg/m³ | 0 – 200 | Coal residue, reduces water need |
| Water | kg/m³ | 120 – 250 | Less water = stronger concrete |
| Superplasticizer | kg/m³ | 0 – 32 | Chemical for workability |
| Coarse Aggregate | kg/m³ | 800 – 1145 | Gravel / crushed stone |
| Fine Aggregate | kg/m³ | 594 – 993 | Sand |
| Age | days | 1 – 365 | Curing time |

---

## 🏆 Strength Classification

| Predicted Strength | Grade | Typical Use |
|---|---|---|
| < 20 MPa | Low Strength | Non-structural (garden walls, fill) |
| 20–40 MPa | Normal Strength | Houses, schools, general construction |
| 40–60 MPa | High Strength | Bridges, high-rise buildings |
| > 60 MPa | Very High Strength | Dams, specialized engineering |

---

## 🔍 Web App Features

- **Number inputs** for all 8 ingredients with valid range hints
- **Instant prediction** on button click
- **Strength gauge** — visual bar showing where the prediction falls
- **Feature importance chart** — shows which ingredients matter most
- **Classification card** — explains what the grade means in practice

---

## 🐙 GitHub Repository

```
https://github.com/kobiOGUA/concrete-strength-predictor
```

Clone with:
```bash
git clone https://github.com/kobiOGUA/concrete-strength-predictor.git
cd concrete-strength-predictor
pip install -r requirements.txt
python model.py
streamlit run app.py
```

---

## ❓ Common Questions

**Q: Do I need to run model.py before the web app?**
A: Yes — once. The saved model files in `model/` are needed. They are already included in the GitHub repo so if you cloned it, you can skip this step.

**Q: What is MPa?**
A: MegaPascal — the unit for compressive strength. Higher = stronger concrete.

**Q: What is R² = 0.882?**
A: The model explains 88.2% of the variation in strength. Above 0.85 is excellent for this type of prediction.

**Q: Can I use my own data?**
A: Yes — replace `concrete_data.csv` with your own (same column names) and re-run `model.py`.

---

*Built with Python · pandas · NumPy · Matplotlib · scikit-learn · Streamlit*
