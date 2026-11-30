import os
import sys
import subprocess
import streamlit as st
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

try:
    import joblib
    import sklearn
    import matplotlib
except ModuleNotFoundError:
    req_path = os.path.join(BASE_DIR, "requirements.txt")
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "--no-cache-dir", "-r", req_path]
    )
    import joblib
    import sklearn
    import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="Concrete Strength Predictor",
    page_icon="🏗",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Cached Loaders ─────────────────────────────────────────────

@st.cache_resource
def load_model():
    model  = joblib.load(os.path.join(BASE_DIR, "model", "rf_model.joblib"))
    scaler = joblib.load(os.path.join(BASE_DIR, "model", "scaler.joblib"))
    return model, scaler

@st.cache_data
def load_dataset():
    return pd.read_csv(os.path.join(BASE_DIR, "concrete_data.csv"))

model, scaler = load_model()
df_data = load_dataset()

FEATURE_NAMES = [
    "cement", "slag", "fly_ash", "water",
    "superplasticizer", "coarse_aggregate", "fine_aggregate", "age"
]
FRIENDLY_NAMES = [
    "Cement", "Slag", "Fly Ash", "Water",
    "Superplasticizer", "Coarse Aggregate", "Fine Aggregate", "Curing Age"
]

# ── Session State Defaults ─────────────────────────────────────
DEFAULTS = {
    "cement": 300.0,
    "slag": 50.0,
    "fly_ash": 100.0,
    "water": 180.0,
    "superplasticizer": 10.0,
    "coarse_aggregate": 970.0,
    "fine_aggregate": 780.0,
    "age": 28,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v
if "guide_step" not in st.session_state:
    st.session_state["guide_step"] = 1
if "has_predicted" not in st.session_state:
    st.session_state["has_predicted"] = True  # show initial prediction right away

def apply_preset(preset_dict):
    for k, v in preset_dict.items():
        st.session_state[k] = v
    st.session_state["has_predicted"] = True

def level_label(z):
    if z < -1.0:
        return "Very Low"
    if z < -0.35:
        return "Below Average"
    if z <= 0.35:
        return "Average"
    if z <= 1.0:
        return "Above Average"
    return "Very High"

# ── CSS — Crisp Light Theme, Modern Cards, High Contrast ───────
st.markdown("""
<style>
    /* ── Force light background everywhere ── */
    .stApp,
    .stApp > div,
    section[data-testid="stMain"],
    section[data-testid="stMain"] > div,
    .block-container { background-color: #F4F6FA !important; }

    /* ── Global readable dark text ── */
    label, .stTextInput label, .stNumberInput label,
    .stSelectbox label, .stRadio label, p, li, span {
        color: #1F2937 !important;
    }

    input[type="number"] {
        color: #1F2937 !important;
        background-color: #FFFFFF !important;
        border-radius: 8px !important;
    }

    /* ── Hero banner ── */
    .hero {
        background: linear-gradient(135deg, #162447 0%, #243B6B 60%, #2E5090 100%);
        padding: 2rem 2.2rem;
        border-radius: 14px;
        margin-bottom: 1.2rem;
        box-shadow: 0 6px 20px rgba(22, 36, 71, 0.14);
    }
    .hero h1 {
        font-size: 2.05rem; font-weight: 800;
        margin: 0; color: #FFFFFF !important;
        letter-spacing: -0.02em;
    }
    .hero p  {
        font-size: 1.02rem; color: #D3E0F5 !important;
        margin: 0.45rem 0 0 0; line-height: 1.5;
    }
    .hero .tag {
        display: inline-block;
        background: rgba(255,255,255,0.16);
        border-radius: 999px;
        padding: 0.25rem 0.85rem;
        font-size: 0.8rem;
        font-weight: 600;
        margin-top: 0.85rem;
        margin-right: 0.45rem;
        color: #EAF1FB !important;
        border: 1px solid rgba(255,255,255,0.28);
    }

    /* ── Quick Start Strip ── */
    .quickstart {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 0.75rem 1.2rem;
        margin-bottom: 1.1rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.6rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.03);
    }
    .qs-item { font-size: 0.88rem; color: #374151 !important; }
    .qs-num {
        display: inline-block;
        background: #162447;
        color: #FFFFFF !important;
        width: 22px; height: 22px;
        line-height: 22px;
        text-align: center;
        border-radius: 50%;
        font-size: 0.75rem;
        font-weight: 700;
        margin-right: 0.4rem;
    }

    /* ── Tabs styling ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        border-bottom: 2px solid #CBD5E1;
        margin-bottom: 1.1rem;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #E8ECF4 !important;
        border-radius: 10px 10px 0 0;
        padding: 0.6rem 1.3rem;
        color: #1F2937 !important;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #162447 !important;
        color: #FFFFFF !important;
    }
    .stTabs [aria-selected="true"] p,
    .stTabs [aria-selected="true"] span {
        color: #FFFFFF !important;
    }

    /* ── Card Containers ── */
    .ui-card {
        background: #FFFFFF;
        border-radius: 12px;
        padding: 1.25rem 1.4rem;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 8px rgba(22, 36, 71, 0.04);
        margin-bottom: 1rem;
    }

    .section-title {
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #475569 !important;
        margin-bottom: 0.65rem;
        border-bottom: 2px solid #E2E8F0;
        padding-bottom: 0.35rem;
    }

    /* ── Result box ── */
    .result-box {
        background: linear-gradient(135deg, #162447 0%, #243B6B 100%);
        border-radius: 14px;
        padding: 1.8rem 1.5rem;
        text-align: center;
        margin: 0.25rem 0 0.85rem 0;
        box-shadow: 0 6px 18px rgba(22, 36, 71, 0.16);
    }
    .result-box .r-label {
        font-size: 0.8rem;
        color: #B6C9E4 !important;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }
    .result-box .r-mpa {
        font-size: 3.5rem;
        font-weight: 800;
        line-height: 1.1;
        color: #FFFFFF !important;
        letter-spacing: -1px;
        margin-top: 0.2rem;
    }
    .result-box .r-unit {
        font-size: 1.25rem;
        font-weight: 500;
        color: #B6C9E4 !important;
    }
    .result-box .r-grade {
        display: inline-block;
        background: rgba(255,255,255,0.16);
        border: 1px solid rgba(255,255,255,0.3);
        border-radius: 999px;
        padding: 0.35rem 1.25rem;
        font-size: 0.95rem;
        font-weight: 700;
        margin-top: 0.85rem;
        color: #FFFFFF !important;
    }

    /* ── Verdict & Guide cards ── */
    .info-card {
        background: #FFFFFF;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #2E6DB4;
        font-size: 0.94rem;
        color: #1F2937 !important;
        line-height: 1.55;
        margin-bottom: 0.9rem;
        box-shadow: 0 2px 6px rgba(0,0,0,0.03);
    }
    .grade-low    { border-left-color: #D97706 !important; }
    .grade-normal { border-left-color: #16A34A !important; }
    .grade-high   { border-left-color: #2563EB !important; }
    .grade-vhigh  { border-left-color: #DC2626 !important; }

    .guide-card {
        background: #FFFFFF;
        border-radius: 12px;
        padding: 1.5rem 1.7rem;
        border: 1px solid #DCE3EE;
        border-left: 6px solid #162447;
        margin-bottom: 1rem;
        box-shadow: 0 2px 10px rgba(22, 36, 71, 0.05);
    }
    .guide-card h3 {
        margin: 0 0 0.6rem 0;
        color: #162447 !important;
        font-size: 1.3rem;
    }
    .guide-card p {
        color: #1F2937 !important;
        font-size: 0.97rem;
        line-height: 1.65;
        margin: 0.35rem 0;
    }

    .trace-step {
        background: #FFFFFF;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        border: 1px solid #E2E8F0;
        margin-bottom: 0.75rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.03);
    }
    .trace-step h4 {
        margin: 0 0 0.4rem 0;
        color: #162447 !important;
        font-size: 1rem;
    }
    .trace-step p {
        margin: 0;
        color: #374151 !important;
        font-size: 0.89rem;
        line-height: 1.55;
    }

    /* ── About cards ── */
    .about-card {
        background: #FFFFFF;
        border-radius: 10px;
        padding: 1.25rem 1.35rem;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #162447;
        height: 100%;
        box-shadow: 0 2px 6px rgba(0,0,0,0.03);
    }
    .about-card h4 {
        font-size: 0.92rem;
        font-weight: 700;
        color: #162447 !important;
        margin: 0 0 0.5rem 0;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .about-card p {
        font-size: 0.9rem;
        color: #374151 !important;
        line-height: 1.6;
        margin: 0;
    }

    /* ── Team footer ── */
    .team-footer {
        background: #162447;
        border-radius: 10px;
        padding: 1.2rem 1.5rem;
        font-size: 0.84rem;
        text-align: center;
        margin-top: 2rem;
        color: #B6C9E4 !important;
    }
    .team-footer strong { color: #FFFFFF !important; }
    .team-footer .tf-lib {
        font-size: 0.76rem;
        margin-top: 0.5rem;
        color: #88A3C7 !important;
    }

    /* ── Number input step buttons (+/−) ── */
    .stNumberInput button {
        color: #1F2937 !important;
        background-color: #EDF1F7 !important;
        border: 1px solid #CBD5E1 !important;
    }
    .stNumberInput button:hover {
        color: #FFFFFF !important;
        background-color: #2E5090 !important;
        border-color: #2E5090 !important;
    }
    .stNumberInput button:active,
    .stNumberInput button:focus {
        color: #FFFFFF !important;
        background-color: #162447 !important;
        border-color: #162447 !important;
    }
    .stNumberInput button svg,
    .stNumberInput button svg path {
        fill: currentColor !important;
        stroke: currentColor !important;
    }

    /* ── Secondary buttons ── */
    .stButton > button[kind="secondary"] {
        background-color: #FFFFFF !important;
        color: #162447 !important;
        border: 1px solid #CBD5E1 !important;
        font-weight: 600;
        border-radius: 8px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }
    .stButton > button[kind="secondary"]:hover {
        background-color: #EBF0FA !important;
        border-color: #162447 !important;
    }

    /* ── Primary button ── */
    .stButton > button[kind="primary"] {
        background-color: #162447 !important;
        color: #FFFFFF !important;
        border: none;
        font-weight: 700;
        padding: 0.7rem 1.2rem;
        border-radius: 8px;
        font-size: 1rem;
        box-shadow: 0 3px 10px rgba(22, 36, 71, 0.2);
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #243B6B !important;
    }
    .stButton > button[kind="primary"] p,
    .stButton > button[kind="primary"] span {
        color: #FFFFFF !important;
    }

    /* ── Expanders ── */
    details {
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 8px !important;
    }
    details summary p { color: #162447 !important; font-weight: 600 !important; }

    header[data-testid="stHeader"] { display: none; }
    .block-container { padding-top: 1.2rem !important; max-width: 1240px; }
</style>
""", unsafe_allow_html=True)

# ── Hero ───────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>Concrete Compressive Strength Predictor</h1>
  <p>Test any concrete mix recipe in seconds — and see step-by-step how our Machine Learning model calculates its strength.</p>
  <span class="tag">Machine Learning — Group 5</span>
  <span class="tag">88.2% Accuracy (R&sup2; = 0.882)</span>
  <span class="tag">Trained on 1,030 Real Lab Mixes</span>
</div>
""", unsafe_allow_html=True)

# ── Main Navigation Tabs ───────────────────────────────────────
tab_predict, tab_guide = st.tabs([
    "Predict & See How It Works",
    "Step-by-Step Project Guide (7 Steps)"
])

# ══════════════════════════════════════════════════════════════
# TAB 1: PREDICTOR + LIVE "HOW IT WORKED" WALKTHROUGH
# ══════════════════════════════════════════════════════════════
with tab_predict:
    st.markdown("""
    <div class="quickstart">
      <div class="qs-item"><span class="qs-num">1</span>Pick an example recipe or enter your own numbers</div>
      <div class="qs-item"><span class="qs-num">2</span>Click <strong>Predict Concrete Strength</strong></div>
      <div class="qs-item"><span class="qs-num">3</span>Read the strength score &amp; scroll down to see how the AI decided</div>
    </div>
    """, unsafe_allow_html=True)

    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        st.markdown('<div class="section-title">Quick-Try Example Recipes</div>', unsafe_allow_html=True)
        p1, p2, p3 = st.columns(3)
        with p1:
            if st.button("Standard House Mix", use_container_width=True):
                apply_preset({
                    "cement": 300.0, "slag": 50.0, "fly_ash": 100.0, "water": 180.0,
                    "superplasticizer": 10.0, "coarse_aggregate": 970.0,
                    "fine_aggregate": 780.0, "age": 28
                })
                st.rerun()
        with p2:
            if st.button("Strong Bridge Mix", use_container_width=True):
                apply_preset({
                    "cement": 480.0, "slag": 120.0, "fly_ash": 0.0, "water": 145.0,
                    "superplasticizer": 20.0, "coarse_aggregate": 950.0,
                    "fine_aggregate": 750.0, "age": 90
                })
                st.rerun()
        with p3:
            if st.button("Weak (Too Much Water)", use_container_width=True):
                apply_preset({
                    "cement": 150.0, "slag": 0.0, "fly_ash": 0.0, "water": 230.0,
                    "superplasticizer": 0.0, "coarse_aggregate": 1050.0,
                    "fine_aggregate": 850.0, "age": 3
                })
                st.rerun()

        st.markdown('<div class="section-title" style="margin-top:0.9rem;">Your Concrete Recipe (Ingredients)</div>', unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            cement = st.number_input(
                "Cement (kg/m³) — the glue", min_value=100.0, max_value=540.0,
                step=5.0, key="cement",
                help="Main binding ingredient. More cement usually means stronger concrete. Range: 100–540 kg/m³")
            fly_ash = st.number_input(
                "Fly Ash (kg/m³) — coal ash filler", min_value=0.0, max_value=200.0,
                step=5.0, key="fly_ash",
                help="Helps reduce water needed. Range: 0–200 kg/m³")
            superplasticizer = st.number_input(
                "Superplasticizer (kg/m³) — flow helper", min_value=0.0, max_value=32.0,
                step=0.5, key="superplasticizer",
                help="Makes concrete easier to pour without adding extra water. Range: 0–32 kg/m³")
            fine_aggregate = st.number_input(
                "Fine Aggregate (kg/m³) — sand", min_value=594.0, max_value=993.0,
                step=10.0, key="fine_aggregate",
                help="Sand that fills small gaps. Range: 594–993 kg/m³")

        with c2:
            slag = st.number_input(
                "Slag (kg/m³) — strength booster", min_value=0.0, max_value=360.0,
                step=5.0, key="slag",
                help="Industrial by-product that boosts long-term strength. Range: 0–360 kg/m³")
            water = st.number_input(
                "Water (kg/m³) — less = stronger", min_value=120.0, max_value=250.0,
                step=2.0, key="water",
                help="Activates cement, but too much water weakens concrete. Range: 120–250 kg/m³")
            coarse_aggregate = st.number_input(
                "Coarse Aggregate (kg/m³) — gravel", min_value=800.0, max_value=1145.0,
                step=10.0, key="coarse_aggregate",
                help="Crushed stone or gravel for bulk. Range: 800–1145 kg/m³")
            age = st.number_input(
                "Curing Age (days) — drying time", min_value=1, max_value=365,
                step=1, key="age",
                help="How many days the concrete cures. Longer curing = stronger. Common: 7, 14, 28, 90 days")

        st.write("")
        if st.button("Predict Concrete Strength", use_container_width=True, type="primary"):
            st.session_state["has_predicted"] = True

    with right:
        st.markdown('<div class="section-title">Prediction Result</div>', unsafe_allow_html=True)

        raw_vals   = [cement, slag, fly_ash, water,
                      superplasticizer, coarse_aggregate, fine_aggregate, age]
        input_arr  = np.array([raw_vals])
        scaled_arr = scaler.transform(input_arr)
        prediction = model.predict(scaled_arr)[0]
        tree_votes = np.array([tree.predict(scaled_arr)[0] for tree in model.estimators_])

        if prediction < 20:
            grade, gcls = "Low Strength (Weak)", "grade-low"
            tip = "Not safe for buildings. Only suitable for garden paths, driveways, or non-structural fill."
        elif prediction < 40:
            grade, gcls = "Normal Strength (Standard)", "grade-normal"
            tip = "Great for everyday construction: houses, schools, offices, and standard floors."
        elif prediction < 60:
            grade, gcls = "High Strength (Heavy Duty)", "grade-high"
            tip = "Strong enough for heavy structures: bridges, tall buildings, and major infrastructure."
        else:
            grade, gcls = "Very High Strength (Specialized)", "grade-vhigh"
            tip = "Extreme strength for specialized engineering: dams, industrial floors, and heavy foundations."

        st.markdown(f"""
        <div class="result-box">
          <div class="r-label">Predicted Compressive Strength</div>
          <div class="r-mpa">{prediction:.2f} <span class="r-unit">MPa</span></div>
          <div><span class="r-grade">{grade}</span></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f'<div class="info-card {gcls}"><strong>What this means:</strong> {tip}</div>',
                    unsafe_allow_html=True)

        # ── Strength gauge ─────────────────────────────────────
        TOTAL = 82.0
        fig, ax = plt.subplots(figsize=(5.5, 1.15))
        fig.patch.set_facecolor("#F4F6FA")
        ax.set_facecolor("#F4F6FA")
        zones = [(20, "#D97706"), (20, "#16A34A"), (20, "#2563EB"), (22, "#DC2626")]
        x0 = 0
        for w, c in zones:
            ax.barh(0, w, left=x0, height=0.55, color=c, alpha=0.22, zorder=1)
            x0 += w
        bar_w = min(prediction, TOTAL)
        ax.barh(0, bar_w, height=0.55, color="#162447", alpha=0.92, zorder=2)

        label_x   = bar_w - 1.5 if bar_w > 12 else bar_w + 1.0
        label_ha  = "right" if bar_w > 12 else "left"
        label_col = "#FFFFFF" if bar_w > 12 else "#162447"
        ax.text(label_x, 0, f"{prediction:.1f}",
                va="center", ha=label_ha, fontsize=9,
                fontweight="bold", color=label_col, zorder=3)
        ax.set_xlim(0, TOTAL)
        ax.set_ylim(-0.55, 0.72)
        ax.axis("off")
        for lbl, pos in [("0", 0), ("20", 20), ("40", 40), ("60", 60), ("82", 82)]:
            ax.text(pos, -0.44, lbl, va="top", ha="center", fontsize=7.5, color="#475569")
        for lbl, pos in [("Weak", 10), ("Normal", 30), ("Strong", 50), ("V.Strong", 71)]:
            ax.text(pos, 0.46, lbl, ha="center", fontsize=7.5, color="#475569", fontweight="bold")
        plt.tight_layout(pad=0)
        st.pyplot(fig, use_container_width=True)
        plt.close()

        # ── Top 3 Drivers Plain-English Summary ────────────────
        fi    = model.feature_importances_
        idx   = np.argsort(fi)
        top_i = int(np.argmax(fi))

        st.markdown('<div class="section-title" style="margin-top:0.85rem;">Which Ingredients Matter Most?</div>',
                    unsafe_allow_html=True)
        bar_colors = ["#DC2626" if i == top_i else "#162447" for i in idx]

        fig2, ax2 = plt.subplots(figsize=(5.5, 2.5))
        fig2.patch.set_facecolor("#F4F6FA")
        ax2.set_facecolor("#F4F6FA")
        ax2.barh([FRIENDLY_NAMES[i] for i in idx], [fi[i] * 100 for i in idx], color=bar_colors)
        ax2.set_xlabel("Share of model's decision (%)", fontsize=8, color="#475569")
        ax2.tick_params(axis="both", labelsize=8.5, colors="#1F2937")
        ax2.spines[["top", "right", "left"]].set_visible(False)
        ax2.spines["bottom"].set_color("#CBD5E1")
        plt.tight_layout()
        st.pyplot(fig2, use_container_width=True)
        plt.close()

    # ── Live "How the AI Calculated This" Walkthrough ──────────
    st.divider()
    st.markdown('<div class="section-title">How Did the AI Calculate Your Result? (Live Breakdown)</div>',
                unsafe_allow_html=True)

    t1, t2, t3 = st.columns(3, gap="medium")

    with t1:
        st.markdown("""
        <div class="trace-step">
          <h4>1. Compare Your Recipe to Average</h4>
          <p>First, the model checks whether each of your ingredients is <strong>Low</strong>, <strong>Average</strong>, or <strong>High</strong> compared to the 1,030 mixes it learned from — so big numbers (Cement ~300) don't unfairly overpower small ones (Superplasticizer ~10).</p>
        </div>
        """, unsafe_allow_html=True)
        scale_df = pd.DataFrame({
            "Ingredient": FRIENDLY_NAMES,
            "Your Value": [round(float(v), 1) for v in raw_vals],
            "Compared to Avg": [level_label(float(z)) for z in scaled_arr[0]],
        })
        st.dataframe(scale_df, use_container_width=True, hide_index=True, height=318)

    with t2:
        st.markdown(f"""
        <div class="trace-step">
          <h4>2. Ask 200 "AI Engineers" to Vote</h4>
          <p>Our Random Forest is like <strong>200 independent engineers</strong>. Each one looks at your recipe and guesses the strength. We average all 200 guesses to get <strong>{prediction:.2f} MPa</strong>.</p>
        </div>
        """, unsafe_allow_html=True)

        fig3, ax3 = plt.subplots(figsize=(4.5, 2.7))
        fig3.patch.set_facecolor("#FFFFFF")
        ax3.set_facecolor("#FFFFFF")
        ax3.hist(tree_votes, bins=16, color="#243B6B", edgecolor="white", alpha=0.88)
        ax3.axvline(prediction, color="#DC2626", linestyle="--", linewidth=2,
                    label=f"Average = {prediction:.2f} MPa")
        ax3.set_title("All 200 Guesses", fontsize=9.5, color="#162447", fontweight="bold")
        ax3.set_xlabel("Guessed Strength (MPa)", fontsize=8, color="#475569")
        ax3.set_ylabel("How Many Engineers", fontsize=8, color="#475569")
        ax3.tick_params(labelsize=8, colors="#1F2937")
        ax3.legend(fontsize=8)
        ax3.spines[["top", "right"]].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig3, use_container_width=True)
        plt.close()

        st.caption(f"Lowest guess: {tree_votes.min():.1f} MPa  •  Highest guess: {tree_votes.max():.1f} MPa")

    with t3:
        st.markdown(f"""
        <div class="trace-step">
          <h4>3. Match to Real-World Use</h4>
          <p>Finally, <strong>{prediction:.2f} MPa</strong> is matched to standard engineering grades so anyone can immediately tell what the concrete is safe to build.</p>
        </div>
        """, unsafe_allow_html=True)
        grade_table = pd.DataFrame({
            "Strength": ["Under 20 MPa", "20 – 40 MPa", "40 – 60 MPa", "Over 60 MPa"],
            "Grade": ["Weak", "Normal", "Strong", "Very Strong"],
            "Used For": ["Paths, garden walls", "Houses, schools", "Bridges, towers", "Dams, heavy eng."],
            "Match": [
                "◀ YOUR MIX" if prediction < 20 else "",
                "◀ YOUR MIX" if 20 <= prediction < 40 else "",
                "◀ YOUR MIX" if 40 <= prediction < 60 else "",
                "◀ YOUR MIX" if prediction >= 60 else "",
            ]
        })
        st.dataframe(grade_table, use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════════════════════
# TAB 2: INTERACTIVE STEP-BY-STEP PROJECT GUIDE
# ══════════════════════════════════════════════════════════════
with tab_guide:
    st.markdown('<div class="section-title">How We Built This Project — 7 Easy Steps</div>', unsafe_allow_html=True)

    STEP_TITLES = [
        "1. Gather Real Examples (Data)",
        "2. Spot Patterns (Charts)",
        "3. Study vs. Exam Split (80/20)",
        "4. Train 200 AI Trees (Model)",
        "5. Check the Exam Score (Accuracy)",
        "6. Save & Put Online (Website)",
        "7. Meet Group 5 (Team Credits)",
    ]

    nav1, nav2, nav3 = st.columns([1, 3, 1])
    with nav1:
        if st.button("← Previous", use_container_width=True,
                     disabled=(st.session_state["guide_step"] <= 1)):
            st.session_state["guide_step"] -= 1
            st.rerun()
    with nav2:
        selected_label = st.selectbox(
            "Jump to step",
            options=STEP_TITLES,
            index=st.session_state["guide_step"] - 1,
            label_visibility="collapsed",
        )
        new_step = STEP_TITLES.index(selected_label) + 1
        if new_step != st.session_state["guide_step"]:
            st.session_state["guide_step"] = new_step
            st.rerun()
    with nav3:
        if st.button("Next →", use_container_width=True,
                     disabled=(st.session_state["guide_step"] >= 7)):
            st.session_state["guide_step"] += 1
            st.rerun()

    step = st.session_state["guide_step"]
    st.progress(step / 7.0, text=f"Step {step} of 7 — {STEP_TITLES[step - 1]}")

    # ── STEP 1 ─────────────────────────────────────────────────
    if step == 1:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 1 — Gather 1,030 Real Concrete Recipes</h3>
          <p><strong>In plain English:</strong> Just like a chef learns from recipes, our AI learns from <strong>1,030 real lab-tested concrete batches</strong>. Every row lists 8 ingredients (cement, water, sand, gravel, etc.) plus how strong that batch turned out.</p>
          <p><strong>Analogy:</strong> Think of it as a giant Excel spreadsheet with 1,030 rows and 9 columns, loaded into Python using <strong>pandas</strong>.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("**Live look at the actual data (first 8 rows):**")
        st.dataframe(df_data.head(8), use_container_width=True, hide_index=True)

        with st.expander("Show the Python code for Step 1"):
            st.code("""import pandas as pd

df = pd.read_csv("concrete_data.csv")
print(df.shape)                # (1030, 9) -> 1,030 rows, 9 columns
print(df.isnull().sum().sum()) # 0 -> no missing data!""", language="python")

    # ── STEP 2 ─────────────────────────────────────────────────
    elif step == 2:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 2 — Spot Patterns With Charts</h3>
          <p><strong>In plain English:</strong> Before teaching the AI, we drew charts to see what makes concrete strong.</p>
          <p><strong>What we discovered:</strong> More <strong>Cement</strong> and longer <strong>Curing Age</strong> make concrete stronger — while adding too much <strong>Water</strong> actually makes it weaker!</p>
        </div>
        """, unsafe_allow_html=True)

        chart_choice = st.radio(
            "Pick a chart to inspect:",
            ["Strength Distribution (How strong are most mixes?)", "Correlation Heatmap (What helps or hurts strength?)"],
            horizontal=True,
        )
        c_img, c_txt = st.columns([1.3, 1])
        if chart_choice.startswith("Strength"):
            with c_img:
                st.image(os.path.join(BASE_DIR, "plots", "strength_distribution.png"), use_container_width=True)
            with c_txt:
                st.markdown("""
                <div class="info-card">
                  <strong>How to read this chart:</strong><br><br>
                  Each bar shows how many concrete mixes landed at that strength. The red dashed line is the average (~37 MPa). Most mixes sit between 20 and 55 MPa.
                </div>
                """, unsafe_allow_html=True)
        else:
            with c_img:
                st.image(os.path.join(BASE_DIR, "plots", "correlation_heatmap.png"), use_container_width=True)
            with c_txt:
                st.markdown("""
                <div class="info-card">
                  <strong>How to read this heatmap:</strong><br><br>
                  &bull; <strong>Warm / Red (+):</strong> Goes up together (more Cement = higher strength).<br>
                  &bull; <strong>Cool / Blue (-):</strong> Goes in opposite directions (more Water = lower strength).
                </div>
                """, unsafe_allow_html=True)

    # ── STEP 3 ─────────────────────────────────────────────────
    elif step == 3:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 3 — Fair Study & Fair Comparison (Split & Scale)</h3>
          <p><strong>1. The 80/20 Study-Exam Split:</strong> We let the AI study <strong>80% of the mixes (824)</strong> and hide <strong>20% (206)</strong> in a locked drawer for a surprise final exam later.</p>
          <p><strong>2. Putting Ingredients on the Same Scale:</strong> Cement is measured in hundreds (~300), while Superplasticizer is tiny (~6). Scaling puts them on a level playing field so the AI doesn't think bigger numbers automatically mean more importance.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-card grade-normal">
          <strong>Important rule — No Cheating:</strong> We calculate the scale using <em>only</em> the 824 study mixes, never the 206 exam mixes. That way the final exam score is 100% honest.
        </div>
        """, unsafe_allow_html=True)

        with st.expander("Show the Python code for Step 3"):
            st.code("""from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42
)

scaler = StandardScaler()
X_train = scaler.fit_transform(X_train) # learn scale from study set ONLY
X_test  = scaler.transform(X_test)      # apply same scale to exam set""", language="python")

    # ── STEP 4 ─────────────────────────────────────────────────
    elif step == 4:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 4 — Train 200 Decision Trees (Random Forest)</h3>
          <p><strong>In plain English:</strong> Instead of relying on a single formula, we trained a <strong>Random Forest</strong> — a team of <strong>200 decision trees</strong>.</p>
          <p><strong>Analogy:</strong> Imagine asking 200 experienced engineers to each look at slightly different past concrete batches and guess the strength of a new mix, then taking their average. Even if a few guess slightly high or low, the group average is remarkably accurate.</p>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("Show the Python code for Step 4"):
            st.code("""from sklearn.ensemble import RandomForestRegressor

model = RandomForestRegressor(
    n_estimators=200,   # 200 decision trees
    max_depth=None,
    random_state=42,    # same result every run
    n_jobs=-1
)
model.fit(X_train, y_train)""", language="python")

    # ── STEP 5 ─────────────────────────────────────────────────
    elif step == 5:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 5 — Grade the Final Exam</h3>
          <p><strong>In plain English:</strong> We unlocked the 206 hidden test mixes and asked the trained AI to predict their strength — without showing it the answers. Then we compared its guesses to the real lab results.</p>
        </div>
        """, unsafe_allow_html=True)

        m1, m2, m3 = st.columns(3)
        m1.metric("Overall Accuracy (R²)", "88.2%", "0.8820 score (1.0 is perfect)")
        m2.metric("Average Error (MAE)", "3.63 MPa", "Off by ~3.6 MPa on a 2–82 scale")
        m3.metric("Consistency (RMSE)", "4.55 MPa", "No wild outlier mistakes")

        p_left, p_right = st.columns(2)
        with p_left:
            st.image(os.path.join(BASE_DIR, "plots", "actual_vs_predicted.png"),
                     caption="Closer to the red line = more accurate prediction", use_container_width=True)
        with p_right:
            st.image(os.path.join(BASE_DIR, "plots", "feature_importance.png"),
                     caption="Cement, Age, and Water matter most", use_container_width=True)

    # ── STEP 6 ─────────────────────────────────────────────────
    elif step == 6:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 6 — Save the Brain & Launch This Website</h3>
          <p><strong>In plain English:</strong> Once the model finished learning, we saved its "brain" (<code>rf_model.joblib</code> and <code>scaler.joblib</code>) so it never has to re-study from scratch.</p>
          <p><strong>Live on the Web:</strong> This website (<code>app.py</code>) loads that saved brain in a split second, lets anyone type in a recipe, and publishes live for free via GitHub + Streamlit Cloud.</p>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("Show the Python code for Step 6"):
            st.code("""# Saved once after training:
joblib.dump(model,  "model/rf_model.joblib")
joblib.dump(scaler, "model/scaler.joblib")

# Loaded instantly by this website:
model  = joblib.load("model/rf_model.joblib")
scaler = joblib.load("model/scaler.joblib")""", language="python")

    # ── STEP 7 ─────────────────────────────────────────────────
    elif step == 7:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 7 — Meet Machine Learning Group 5</h3>
          <p>Every member of our 9-person team owned a specific part of building, testing, documenting, and deploying this project.</p>
        </div>
        """, unsafe_allow_html=True)

        credits_df = pd.DataFrame([
            ("Nnamdi-Ebilah Emmanuel Chimela", "Dataset & EDA", "Sourced UCI dataset, loaded with pandas, ran missing-value checks, built strength histogram."),
            ("Nwachi-Nobert Albert Chisom", "Preprocessing & Scaling", "Implemented 80/20 split and StandardScaler (fit on training data only to avoid leakage)."),
            ("Obi David Chinecherem", "Model Selection & Training", "Selected RandomForestRegressor (200 trees), tuned settings, and trained the model."),
            ("Odewunmi Ayanfeoluwa", "Evaluation & Metrics", "Computed R² (0.882), MAE (3.63), RMSE (4.55) and built Actual vs Predicted chart."),
            ("Ogbolu Chietomgi Ifeoma Esther", "Model Saving & Loading", "Implemented joblib saving/loading of model, scaler, and error handling."),
            ("Oguadinma Kobichukwura", "Heatmap & Web UI", "Built correlation heatmap and this interactive Streamlit web app (app.py)."),
            ("Ogunade Ibukunoluwa Solomon", "Feature Importance Chart", "Extracted model feature weights and plotted ranked bar chart."),
            ("Ojo Inioluwa Joel", "CLI Predictor (predict.py)", "Built the command-line predictor script with strength grade classification."),
            ("Okafor Chikamso Praise", "Docs, Structure & Deployment", "Organised folders, requirements.txt, GitHub deployment, USER_GUIDE.md & PROJECT_BREAKDOWN.md."),
        ], columns=["Team Member", "Role", "What They Built & How"])
        st.dataframe(credits_df, use_container_width=True, hide_index=True)

# ── About section ──────────────────────────────────────────────
st.divider()
st.markdown('<div class="section-title">Quick Reference</div>', unsafe_allow_html=True)

a1, a2, a3 = st.columns(3)
with a1:
    st.markdown("""
    <div class="about-card">
      <h4>What is MPa?</h4>
      <p>MegaPascal — how we measure how much squeezing force concrete can take before cracking. Higher MPa = stronger concrete.</p>
    </div>
    """, unsafe_allow_html=True)
with a2:
    st.markdown("""
    <div class="about-card">
      <h4>Why use AI instead of waiting?</h4>
      <p>Traditional lab testing takes 28 days of curing before you can crush a block. This tool predicts strength in under 1 second before mixing.</p>
    </div>
    """, unsafe_allow_html=True)
with a3:
    st.markdown("""
    <div class="about-card">
      <h4>Strength grades</h4>
      <p>
        Under 20 MPa — Weak (paths, fill)<br>
        20–40 MPa — Normal (houses, offices)<br>
        40–60 MPa — Strong (bridges, towers)<br>
        Over 60 MPa — Very Strong (dams)
      </p>
    </div>
    """, unsafe_allow_html=True)

# ── Team footer ────────────────────────────────────────────────
st.markdown("""
<div class="team-footer">
  <strong>Machine Learning  —  Group 5</strong><br>
  Nnamdi-Ebilah Emmanuel &nbsp;|&nbsp; Nwachi-Nobert Albert &nbsp;|&nbsp; Obi David Chinecherem &nbsp;|&nbsp;
  Odewunmi Ayanfeoluwa &nbsp;|&nbsp; Ogbolu Chietomgi Ifeoma &nbsp;|&nbsp; Oguadinma Kobichukwura &nbsp;|&nbsp;
  Ogunade Ibukunoluwa Solomon &nbsp;|&nbsp; Ojo Inioluwa Joel &nbsp;|&nbsp; Okafor Chikamso Praise
  <div class="tf-lib">Built with Python &middot; pandas &middot; NumPy &middot; Matplotlib &middot; scikit-learn &middot; Streamlit</div>
</div>
""", unsafe_allow_html=True)
