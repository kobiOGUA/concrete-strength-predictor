# 🏗️ Concrete Compressive Strength Predictor — User Guide

A simple machine learning tool that predicts how strong a concrete mix will be (in MPa — MegaPascals) based on its ingredients and curing age.

---

## 📁 Project Files

```
ML Project/
├── concrete_data.csv       ← the dataset (1030 concrete mix samples)
├── model.py                ← trains the model and generates plots
├── predict.py              ← use this to make your own predictions
├── model/                  ← saved model files (created after training)
│   ├── rf_model.joblib
│   ├── scaler.joblib
│   └── feature_names.joblib
└── plots/                  ← charts and graphs (created after training)
    ├── strength_distribution.png
    ├── correlation_heatmap.png
    └── actual_vs_predicted.png
```

---

## ⚙️ Step 1 — Install Required Libraries

Open your terminal (Command Prompt or PowerShell) and run:

```bash
pip install pandas numpy matplotlib scikit-learn joblib
```

You only need to do this **once**.

---

## 🏋️ Step 2 — Train the Model

Run the training script:

```bash
python model.py
```

This will:
- Load the dataset from `concrete_data.csv`
- Show statistics about the data
- Train a Random Forest model on 80% of the data
- Evaluate it on the remaining 20%
- Print accuracy metrics (R², MAE, RMSE) in the terminal
- Save plots to the `plots/` folder
- Save the trained model to the `model/` folder

> **You only need to run this once.** After training, the model is saved and ready.

---

## 🔮 Step 3 — Make a Prediction

Open `predict.py` in any text editor (Notepad, VS Code, etc.).

At the top of the file, you will see:

```python
cement             = 300.0   # kg/m³
slag               = 50.0    # kg/m³
fly_ash            = 100.0   # kg/m³
water              = 180.0   # kg/m³
superplasticizer   = 10.0    # kg/m³
coarse_aggregate   = 970.0   # kg/m³
fine_aggregate     = 780.0   # kg/m³
age                = 28      # days
```

**Change these numbers** to match the concrete mix you want to test, then save the file and run:

```bash
python predict.py
```

### Example Output

```
=======================================================
   CONCRETE COMPRESSIVE STRENGTH PREDICTOR
=======================================================

  Input Summary:
    Cement                    300.0  kg/m³
    Slag                       50.0  kg/m³
    Fly Ash                   100.0  kg/m³
    Water                     180.0  kg/m³
    Superplasticizer           10.0  kg/m³
    Coarse Aggregate          970.0  kg/m³
    Fine Aggregate            780.0  kg/m³
    Age                          28  days

  ► Predicted Compressive Strength: 36.47 MPa
  ► Classification: Normal Strength (20–40 MPa) — suitable for general construction

=======================================================
```

---

## 📊 Understanding the Inputs

| Input | Unit | Typical Range | What it is |
|---|---|---|---|
| Cement | kg/m³ | 100 – 540 | Main binding ingredient |
| Slag | kg/m³ | 0 – 360 | Industrial by-product that improves strength |
| Fly Ash | kg/m³ | 0 – 200 | Coal combustion residue, reduces water need |
| Water | kg/m³ | 120 – 250 | Activates the cement; less = stronger |
| Superplasticizer | kg/m³ | 0 – 32 | Chemical additive for workability |
| Coarse Aggregate | kg/m³ | 800 – 1145 | Gravel / crushed stone |
| Fine Aggregate | kg/m³ | 594 – 993 | Sand |
| Age | days | 1, 3, 7, 28, 90 … | How long the concrete has cured |

---

## 🏆 Strength Classification

| Predicted Strength | Grade | Typical Use |
|---|---|---|
| < 20 MPa | Low Strength | Non-structural (pavements, fill) |
| 20 – 40 MPa | Normal Strength | Residential & general construction |
| 40 – 60 MPa | High Strength | Bridges, high-rise buildings |
| > 60 MPa | Very High Strength | Specialized structural engineering |

---

## 🔍 Understanding the Plots

After running `model.py`, open the `plots/` folder:

| Plot | What it shows |
|---|---|
| `strength_distribution.png` | How strength is spread across all 1030 samples |
| `correlation_heatmap.png` | Which ingredients are most related to strength |
| `actual_vs_predicted.png` | How closely predictions match the real values (dots near the red line = good) |

---

## ❓ Common Questions

**Q: What does MPa mean?**
A: MegaPascal — the unit for measuring compressive strength. The higher the number, the stronger the concrete.

**Q: What is R² Score?**
A: A score from 0 to 1. Closer to 1.0 = the model explains the data very well. Above 0.85 is considered good for this type of prediction.

**Q: Can I use my own data?**
A: Yes! Replace the contents of `concrete_data.csv` with your own data, keeping the same column names, then re-run `model.py`.

**Q: Do I need an internet connection?**
A: No. After the initial library install, everything runs fully offline.

---

*Built with Python · pandas · NumPy · Matplotlib · scikit-learn*
