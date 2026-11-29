import streamlit as st
import numpy as np
import joblib
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="Concrete Strength Predictor",
    page_icon="🏗",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Load model ─────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_resource
def load_model():
    model  = joblib.load(os.path.join(BASE_DIR, "model", "rf_model.joblib"))
    scaler = joblib.load(os.path.join(BASE_DIR, "model", "scaler.joblib"))
    return model, scaler

model, scaler = load_model()

# ── Custom CSS ─────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #F7F8FA; }

    /* Hero banner */
    .hero {
        background: linear-gradient(135deg, #1C2951 0%, #2E4A7A 100%);
        color: white;
        padding: 2.5rem 2rem 2rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
    }
    .hero h1 { font-size: 2.2rem; font-weight: 700; margin: 0; color: white; }
    .hero p  { font-size: 1.0rem; color: #C8D8F0; margin: 0.4rem 0 0 0; }
    .hero .tag {
        display: inline-block;
        background: rgba(255,255,255,0.15);
        border-radius: 20px;
        padding: 0.2rem 0.75rem;
        font-size: 0.8rem;
        margin-top: 0.75rem;
        color: #D8E6F5;
    }

    /* Result box */
    .result-box {
        background: #1C2951;
        color: white;
        border-radius: 12px;
        padding: 2rem;
        text-align: center;
        margin: 1rem 0;
    }
    .result-box .mpa {
        font-size: 3.5rem;
        font-weight: 800;
        line-height: 1.1;
        letter-spacing: -1px;
    }
    .result-box .label { font-size: 1rem; color: #A0B4C8; margin-top: 0.3rem; }
    .result-box .grade {
        display: inline-block;
        background: rgba(255,255,255,0.15);
        border-radius: 8px;
        padding: 0.4rem 1.2rem;
        font-size: 1.0rem;
        font-weight: 600;
        margin-top: 0.9rem;
        color: white;
    }

    /* Section header */
    .section-title {
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #6B6B6B;
        margin-bottom: 0.6rem;
        border-bottom: 2px solid #E8E8E8;
        padding-bottom: 0.3rem;
    }

    /* Info card */
    .info-card {
        background: white;
        border-radius: 10px;
        padding: 1.2rem 1.4rem;
        border-left: 4px solid #2E6DB4;
        margin-bottom: 0.8rem;
        font-size: 0.92rem;
        color: #2C2C2C;
    }

    /* Grade colours */
    .grade-low    { border-color: #E8C46A !important; }
    .grade-normal { border-color: #1E7E4E !important; }
    .grade-high   { border-color: #2E6DB4 !important; }
    .grade-vhigh  { border-color: #AA2E25 !important; }

    /* Team credit footer */
    .team-footer {
        background: #1C2951;
        color: #A0B4C8;
        border-radius: 10px;
        padding: 1rem 1.5rem;
        font-size: 0.82rem;
        text-align: center;
        margin-top: 2rem;
    }

    /* Hide default Streamlit header */
    header[data-testid="stHeader"] { display: none; }
    .block-container { padding-top: 1.5rem; }
</style>
""", unsafe_allow_html=True)

# ── Hero ───────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>Concrete Compressive Strength Predictor</h1>
  <p>Enter the mix composition below to predict the compressive strength of concrete in MPa.</p>
  <span class="tag">Machine Learning Group 5</span>
  <span class="tag">Random Forest Regressor &nbsp;|&nbsp; R² = 0.882</span>
</div>
""", unsafe_allow_html=True)

# ── Layout: inputs left, results right ─────────────────────────
left, right = st.columns([1.1, 0.9], gap="large")

with left:
    st.markdown('<div class="section-title">Mix Composition Inputs</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        cement = st.number_input(
            "Cement (kg/m³)", min_value=100.0, max_value=540.0,
            value=300.0, step=5.0,
            help="Primary binding material. Typical range: 100–540 kg/m³")
        fly_ash = st.number_input(
            "Fly Ash (kg/m³)", min_value=0.0, max_value=200.0,
            value=100.0, step=5.0,
            help="Coal combustion residue. Reduces water demand. Range: 0–200 kg/m³")
        superplasticizer = st.number_input(
            "Superplasticizer (kg/m³)", min_value=0.0, max_value=32.0,
            value=10.0, step=0.5,
            help="Chemical admixture for workability. Range: 0–32 kg/m³")
        fine_aggregate = st.number_input(
            "Fine Aggregate (kg/m³)", min_value=594.0, max_value=993.0,
            value=780.0, step=10.0,
            help="Sand. Range: 594–993 kg/m³")

    with c2:
        slag = st.number_input(
            "Slag (kg/m³)", min_value=0.0, max_value=360.0,
            value=50.0, step=5.0,
            help="Blast furnace by-product. Improves long-term strength. Range: 0–360 kg/m³")
        water = st.number_input(
            "Water (kg/m³)", min_value=120.0, max_value=250.0,
            value=180.0, step=2.0,
            help="Less water = stronger concrete. Range: 120–250 kg/m³")
        coarse_aggregate = st.number_input(
            "Coarse Aggregate (kg/m³)", min_value=800.0, max_value=1145.0,
            value=970.0, step=10.0,
            help="Gravel or crushed stone. Range: 800–1145 kg/m³")
        age = st.number_input(
            "Curing Age (days)", min_value=1, max_value=365,
            value=28, step=1,
            help="How long the concrete has cured. Longer = stronger. Common values: 1, 3, 7, 14, 28, 56, 90")

    st.markdown("")
    predict_btn = st.button("Predict Compressive Strength", use_container_width=True, type="primary")

# ── Results ────────────────────────────────────────────────────
with right:
    st.markdown('<div class="section-title">Prediction Result</div>', unsafe_allow_html=True)

    if predict_btn:
        input_arr = np.array([[
            cement, slag, fly_ash, water,
            superplasticizer, coarse_aggregate, fine_aggregate, age
        ]])
        scaled     = scaler.transform(input_arr)
        prediction = model.predict(scaled)[0]

        # Grade
        if prediction < 20:
            grade     = "Low Strength"
            grade_cls = "grade-low"
            grade_tip = "Not suitable for structural use. Appropriate for garden walls, footpaths, and non-load-bearing fill."
        elif prediction < 40:
            grade     = "Normal Strength"
            grade_cls = "grade-normal"
            grade_tip = "Suitable for general construction: houses, schools, offices, and standard infrastructure."
        elif prediction < 60:
            grade     = "High Strength"
            grade_cls = "grade-high"
            grade_tip = "Suitable for heavy-load structures: bridges, high-rise buildings, and major infrastructure."
        else:
            grade     = "Very High Strength"
            grade_cls = "grade-vhigh"
            grade_tip = "Specialized structural engineering: dams, industrial floors, and nuclear structures."

        st.markdown(f"""
        <div class="result-box">
          <div class="label">Predicted Compressive Strength</div>
          <div class="mpa">{prediction:.2f} MPa</div>
          <div><span class="grade">{grade}</span></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f'<div class="info-card {grade_cls}">{grade_tip}</div>', unsafe_allow_html=True)

        # ── Gauge-style bar chart ──────────────────────────────
        fig, ax = plt.subplots(figsize=(5.5, 1.2))
        fig.patch.set_facecolor("#F7F8FA")
        ax.set_facecolor("#F7F8FA")
        total = 82.0
        zones = [(20, "#E8C46A"), (20, "#1E7E4E"), (20, "#2E6DB4"), (22, "#AA2E25")]
        x = 0
        for w, c in zones:
            ax.barh(0, w, left=x, height=0.5, color=c, alpha=0.25)
            x += w
        ax.barh(0, min(prediction, total), height=0.5,
                color="#1C2951", alpha=0.85)
        ax.set_xlim(0, total)
        ax.set_ylim(-0.5, 0.5)
        ax.axis("off")
        ax.text(min(prediction, total - 2), 0, f"{prediction:.1f}",
                va="center", ha="right", fontsize=9, fontweight="bold",
                color="white")
        for label, pos in [("0", 0), ("20", 20), ("40", 40), ("60", 60), ("82", 82)]:
            ax.text(pos, -0.42, label, va="top", ha="center",
                    fontsize=7.5, color="#6B6B6B")
        ax.text(10, 0.38, "Low",    ha="center", fontsize=7, color="#888")
        ax.text(30, 0.38, "Normal", ha="center", fontsize=7, color="#888")
        ax.text(50, 0.38, "High",   ha="center", fontsize=7, color="#888")
        ax.text(71, 0.38, "V. High",ha="center", fontsize=7, color="#888")
        plt.tight_layout(pad=0)
        st.pyplot(fig, use_container_width=True)
        plt.close()

        # ── Ingredient contribution bar ────────────────────────
        st.markdown('<div class="section-title" style="margin-top:1rem;">Feature Importance (model weights)</div>', unsafe_allow_html=True)
        fi = model.feature_importances_
        names = ["cement","slag","fly_ash","water","superplasticizer","coarse_agg","fine_agg","age"]
        vals  = [cement, slag, fly_ash, water, superplasticizer, coarse_aggregate, fine_aggregate, age]
        idx   = np.argsort(fi)[::-1]

        fig2, ax2 = plt.subplots(figsize=(5.5, 2.8))
        fig2.patch.set_facecolor("#F7F8FA")
        ax2.set_facecolor("#F7F8FA")
        colors = ["#1C2951" if i != np.argmax(fi) else "#AA2E25" for i in range(8)]
        bars = ax2.barh([names[i] for i in idx[::-1]],
                        [fi[i] for i in idx[::-1]],
                        color=[colors[i] for i in idx[::-1]])
        ax2.set_xlabel("Importance score", fontsize=8, color="#6B6B6B")
        ax2.tick_params(labelsize=8, colors="#2C2C2C")
        ax2.spines[["top","right","left"]].set_visible(False)
        ax2.spines["bottom"].set_color("#E8E8E8")
        ax2.xaxis.set_tick_params(colors="#6B6B6B")
        plt.tight_layout()
        st.pyplot(fig2, use_container_width=True)
        plt.close()

    else:
        st.markdown("""
        <div style="background:white;border-radius:12px;padding:3rem 2rem;text-align:center;
                    color:#6B6B6B;border:2px dashed #E0E0E0;margin-top:0.5rem;">
            <div style="font-size:1.1rem;font-weight:600;color:#2C2C2C;margin-bottom:0.5rem;">
                Fill in the mix composition and click Predict
            </div>
            <div style="font-size:0.9rem;">
                Results will appear here — strength in MPa, classification, and feature importance chart.
            </div>
        </div>
        """, unsafe_allow_html=True)

# ── Info section ───────────────────────────────────────────────
st.divider()
st.markdown('<div class="section-title">About This Tool</div>', unsafe_allow_html=True)

a1, a2, a3 = st.columns(3)
with a1:
    st.markdown("""
    **What is MPa?**
    MegaPascal — the standard unit for compressive strength. Higher MPa = stronger concrete.
    The tool predicts this from your mix recipe in under one second.
    """)
with a2:
    st.markdown("""
    **How does the model work?**
    A Random Forest Regressor trained on 1,030 real concrete samples.
    200 decision trees each make a prediction; the average is returned.
    Test accuracy: R² = 0.882, MAE = 3.63 MPa.
    """)
with a3:
    st.markdown("""
    **Strength grades**
    - Below 20 MPa — Low (non-structural)
    - 20–40 MPa — Normal (general construction)
    - 40–60 MPa — High (bridges, high-rise)
    - Above 60 MPa — Very High (specialized)
    """)

# ── Team footer ────────────────────────────────────────────────
st.markdown("""
<div class="team-footer">
    <strong style="color:white;">Machine Learning Group 5</strong><br>
    Nnamdi-Ebilah Emmanuel &nbsp;|&nbsp; Nwachi-Nobert Albert &nbsp;|&nbsp; Obi David Chinecherem &nbsp;|&nbsp;
    Odewunmi Ayanfeoluwa &nbsp;|&nbsp; Ogbolu Chietomgi Ifeoma &nbsp;|&nbsp; Oguadinma Kobichukwura &nbsp;|&nbsp;
    Ogunade Ibukunoluwa Solomon &nbsp;|&nbsp; Ojo Inioluwa Joel &nbsp;|&nbsp; Okafor Chikamso Praise<br>
    <span style="font-size:0.75rem;margin-top:0.4rem;display:block;">
        Built with Python · pandas · NumPy · Matplotlib · scikit-learn · Streamlit
    </span>
</div>
""", unsafe_allow_html=True)
