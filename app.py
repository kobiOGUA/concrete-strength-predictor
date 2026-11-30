import streamlit as st
import numpy as np
import joblib
import os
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

# ── Load model ─────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_resource
def load_model():
    model  = joblib.load(os.path.join(BASE_DIR, "model", "rf_model.joblib"))
    scaler = joblib.load(os.path.join(BASE_DIR, "model", "scaler.joblib"))
    return model, scaler

model, scaler = load_model()

# ── CSS — all colours explicit, no inheritance ─────────────────
st.markdown("""
<style>
    /* ── Force light background everywhere ── */
    .stApp,
    .stApp > div,
    section[data-testid="stMain"],
    section[data-testid="stMain"] > div,
    .block-container { background-color: #F7F8FA !important; }

    /* ── Widget labels: always dark ── */
    label, .stTextInput label, .stNumberInput label,
    .stSelectbox label, p, li, span {
        color: #2C2C2C !important;
    }

    /* ── Number input text ── */
    input[type="number"] {
        color: #2C2C2C !important;
        background-color: #FFFFFF !important;
    }

    /* ── Hero banner ── */
    .hero {
        background: linear-gradient(135deg, #1C2951 0%, #2E4A7A 100%);
        padding: 2.2rem 2rem 1.8rem 2rem;
        border-radius: 10px;
        margin-bottom: 1.5rem;
    }
    .hero h1 {
        font-size: 2.0rem; font-weight: 700;
        margin: 0; color: #FFFFFF !important;
    }
    .hero p  { font-size: 1rem; color: #C8D8F0 !important; margin: 0.4rem 0 0 0; }
    .hero .tag {
        display: inline-block;
        background: rgba(255,255,255,0.18);
        border-radius: 20px;
        padding: 0.2rem 0.75rem;
        font-size: 0.8rem;
        margin-top: 0.75rem;
        color: #DCE9F8 !important;
        border: 1px solid rgba(255,255,255,0.25);
    }

    /* ── Section label ── */
    .section-title {
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #555555 !important;
        margin-bottom: 0.6rem;
        border-bottom: 2px solid #D8D8D8;
        padding-bottom: 0.3rem;
    }

    /* ── Result box (navy bg, white text) ── */
    .result-box {
        background: #1C2951;
        border-radius: 10px;
        padding: 1.8rem 1.5rem;
        text-align: center;
        margin: 0.5rem 0 0.8rem 0;
    }
    .result-box .r-label {
        font-size: 0.85rem;
        color: #A0B8D0 !important;
        font-weight: 500;
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }
    .result-box .r-mpa {
        font-size: 3.4rem;
        font-weight: 800;
        line-height: 1.1;
        color: #FFFFFF !important;
        letter-spacing: -1px;
    }
    .result-box .r-unit {
        font-size: 1.2rem;
        font-weight: 400;
        color: #A0B8D0 !important;
    }
    .result-box .r-grade {
        display: inline-block;
        background: rgba(255,255,255,0.14);
        border: 1px solid rgba(255,255,255,0.25);
        border-radius: 6px;
        padding: 0.35rem 1.2rem;
        font-size: 0.95rem;
        font-weight: 600;
        margin-top: 0.9rem;
        color: #FFFFFF !important;
    }

    /* ── Info card (white bg, dark text) ── */
    .info-card {
        background: #FFFFFF;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        border-left: 4px solid #2E6DB4;
        font-size: 0.9rem;
        color: #2C2C2C !important;
        line-height: 1.55;
    }
    .grade-low    { border-left-color: #C8963E !important; }
    .grade-normal { border-left-color: #1A6B40 !important; }
    .grade-high   { border-left-color: #2057A0 !important; }
    .grade-vhigh  { border-left-color: #9A2520 !important; }

    /* ── Placeholder (before predict) ── */
    .placeholder {
        background: #FFFFFF;
        border-radius: 10px;
        padding: 3rem 2rem;
        text-align: center;
        border: 2px dashed #CCCCCC;
        margin-top: 0.5rem;
    }
    .placeholder .ph-title {
        font-size: 1.05rem;
        font-weight: 600;
        color: #2C2C2C !important;
        margin-bottom: 0.5rem;
    }
    .placeholder .ph-sub {
        font-size: 0.88rem;
        color: #666666 !important;
    }

    /* ── About cards ── */
    .about-card {
        background: #FFFFFF;
        border-radius: 8px;
        padding: 1.2rem 1.3rem;
        border-top: 3px solid #1C2951;
        height: 100%;
    }
    .about-card h4 {
        font-size: 0.9rem;
        font-weight: 700;
        color: #1C2951 !important;
        margin: 0 0 0.5rem 0;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .about-card p {
        font-size: 0.88rem;
        color: #333333 !important;
        line-height: 1.6;
        margin: 0;
    }

    /* ── Team footer (navy bg, light text) ── */
    .team-footer {
        background: #1C2951;
        border-radius: 8px;
        padding: 1.1rem 1.5rem;
        font-size: 0.82rem;
        text-align: center;
        margin-top: 2rem;
        color: #A0B8D0 !important;
    }
    .team-footer strong { color: #FFFFFF !important; }
    .team-footer .tf-lib {
        font-size: 0.74rem;
        margin-top: 0.5rem;
        color: #7090B0 !important;
    }

    /* ── Number input step buttons (+/−) — all states ── */
    .stNumberInput button {
        color: #2C2C2C !important;
        background-color: #EEEEEE !important;
        border: 1px solid #CCCCCC !important;
    }
    .stNumberInput button:hover {
        color: #FFFFFF !important;
        background-color: #2E4A7A !important;
        border-color: #2E4A7A !important;
    }
    .stNumberInput button:active,
    .stNumberInput button:focus {
        color: #FFFFFF !important;
        background-color: #1C2951 !important;
        border-color: #1C2951 !important;
    }
    /* Icons inside the step buttons */
    .stNumberInput button svg,
    .stNumberInput button svg path {
        fill: currentColor !important;
        stroke: currentColor !important;
    }

    /* ── Input focus ring ── */
    .stNumberInput input:focus {
        border-color: #2E4A7A !important;
        box-shadow: 0 0 0 2px rgba(46,74,122,0.25) !important;
        color: #2C2C2C !important;
        background-color: #FFFFFF !important;
    }

    /* ── Predict button ── */
    .stButton > button[kind="primary"] {
        background-color: #1C2951 !important;
        color: #FFFFFF !important;
        border: none;
        font-weight: 600;
        padding: 0.6rem 1.2rem;
        border-radius: 6px;
        font-size: 0.95rem;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: #2E4A7A !important;
    }

    /* ── Hide default header / reduce top padding ── */
    header[data-testid="stHeader"] { display: none; }
    .block-container { padding-top: 1.2rem !important; }
</style>
""", unsafe_allow_html=True)

# ── Hero ───────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>Concrete Compressive Strength Predictor</h1>
  <p>Enter the mix composition to predict concrete strength in MPa. Results are instant.</p>
  <span class="tag">Machine Learning  —  Group 5</span>
  <span class="tag">Random Forest Regressor &nbsp;|&nbsp; R&sup2; = 0.882 &nbsp;|&nbsp; MAE = 3.63 MPa</span>
</div>
""", unsafe_allow_html=True)

# ── Layout ─────────────────────────────────────────────────────
left, right = st.columns([1.1, 0.9], gap="large")

with left:
    st.markdown('<div class="section-title">Mix Composition Inputs</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        cement = st.number_input(
            "Cement (kg/m³)", min_value=100.0, max_value=540.0,
            value=300.0, step=5.0,
            help="Primary binder. Range: 100–540 kg/m³")
        fly_ash = st.number_input(
            "Fly Ash (kg/m³)", min_value=0.0, max_value=200.0,
            value=100.0, step=5.0,
            help="Coal residue, reduces water demand. Range: 0–200 kg/m³")
        superplasticizer = st.number_input(
            "Superplasticizer (kg/m³)", min_value=0.0, max_value=32.0,
            value=10.0, step=0.5,
            help="Chemical for workability. Range: 0–32 kg/m³")
        fine_aggregate = st.number_input(
            "Fine Aggregate (kg/m³)", min_value=594.0, max_value=993.0,
            value=780.0, step=10.0,
            help="Sand. Range: 594–993 kg/m³")

    with c2:
        slag = st.number_input(
            "Slag (kg/m³)", min_value=0.0, max_value=360.0,
            value=50.0, step=5.0,
            help="Blast furnace by-product, improves strength. Range: 0–360 kg/m³")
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
            help="Longer curing = stronger. Common values: 1, 7, 14, 28, 56, 90 days")

    st.write("")
    predict_btn = st.button("Predict Compressive Strength",
                            use_container_width=True, type="primary")

# ── Results ────────────────────────────────────────────────────
with right:
    st.markdown('<div class="section-title">Prediction Result</div>', unsafe_allow_html=True)

    if predict_btn:
        input_arr  = np.array([[cement, slag, fly_ash, water,
                                 superplasticizer, coarse_aggregate,
                                 fine_aggregate, age]])
        prediction = model.predict(scaler.transform(input_arr))[0]

        # Classification
        if prediction < 20:
            grade, gcls = "Low Strength",       "grade-low"
            tip = "Not suitable for structural use. Appropriate for garden walls, footpaths, and non-load-bearing fill."
        elif prediction < 40:
            grade, gcls = "Normal Strength",    "grade-normal"
            tip = "Suitable for general construction: houses, schools, offices, and standard infrastructure."
        elif prediction < 60:
            grade, gcls = "High Strength",      "grade-high"
            tip = "Suitable for heavy-load structures: bridges, high-rise buildings, and major infrastructure."
        else:
            grade, gcls = "Very High Strength", "grade-vhigh"
            tip = "Specialized structural engineering: dams, industrial floors, and nuclear structures."

        # Result box
        st.markdown(f"""
        <div class="result-box">
          <div class="r-label">Predicted Compressive Strength</div>
          <div class="r-mpa">{prediction:.2f} <span class="r-unit">MPa</span></div>
          <div><span class="r-grade">{grade}</span></div>
        </div>
        """, unsafe_allow_html=True)

        # Info card
        st.markdown(f'<div class="info-card {gcls}">{tip}</div>',
                    unsafe_allow_html=True)

        # ── Strength gauge ─────────────────────────────────────
        TOTAL = 82.0
        fig, ax = plt.subplots(figsize=(5.5, 1.1))
        fig.patch.set_facecolor("#F7F8FA")
        ax.set_facecolor("#F7F8FA")

        zones = [(20, "#D4A030"), (20, "#1A6B40"), (20, "#2057A0"), (22, "#9A2520")]
        x0 = 0
        for w, c in zones:
            ax.barh(0, w, left=x0, height=0.55, color=c, alpha=0.22, zorder=1)
            x0 += w

        bar_w = min(prediction, TOTAL)
        ax.barh(0, bar_w, height=0.55, color="#1C2951", alpha=0.90, zorder=2)

        # Label position: inside bar if wide enough, outside if too short
        label_x = bar_w - 1.5 if bar_w > 12 else bar_w + 1.0
        label_ha = "right" if bar_w > 12 else "left"
        label_col = "#FFFFFF" if bar_w > 12 else "#1C2951"
        ax.text(label_x, 0, f"{prediction:.1f}",
                va="center", ha=label_ha, fontsize=9,
                fontweight="bold", color=label_col, zorder=3)

        ax.set_xlim(0, TOTAL)
        ax.set_ylim(-0.55, 0.7)
        ax.axis("off")

        for lbl, pos in [("0", 0), ("20", 20), ("40", 40), ("60", 60), ("82", 82)]:
            ax.text(pos, -0.44, lbl, va="top", ha="center",
                    fontsize=7.5, color="#555555")
        for lbl, pos in [("Low", 10), ("Normal", 30), ("High", 50), ("V.High", 71)]:
            ax.text(pos, 0.46, lbl, ha="center", fontsize=7, color="#666666")

        plt.tight_layout(pad=0)
        st.pyplot(fig, use_container_width=True)
        plt.close()

        # ── Feature importance chart ───────────────────────────
        st.markdown('<div class="section-title" style="margin-top:0.9rem;">Feature Importance</div>',
                    unsafe_allow_html=True)

        fi      = model.feature_importances_
        f_names = ["cement","slag","fly_ash","water","superplasticizer",
                   "coarse_agg","fine_agg","age"]
        idx     = np.argsort(fi)         # ascending for horizontal bar
        top_i   = int(np.argmax(fi))

        bar_colors = ["#AA3528" if i == top_i else "#1C2951" for i in idx]

        fig2, ax2 = plt.subplots(figsize=(5.5, 2.7))
        fig2.patch.set_facecolor("#F7F8FA")
        ax2.set_facecolor("#F7F8FA")

        ax2.barh([f_names[i] for i in idx],
                 [fi[i] for i in idx],
                 color=bar_colors, zorder=2)

        ax2.set_xlabel("Importance score", fontsize=8, color="#555555")
        ax2.tick_params(axis="both", labelsize=8, colors="#333333")
        ax2.spines[["top","right","left"]].set_visible(False)
        ax2.spines["bottom"].set_color("#CCCCCC")
        ax2.xaxis.set_tick_params(colors="#555555")
        ax2.set_facecolor("#F7F8FA")
        fig2.patch.set_facecolor("#F7F8FA")

        plt.tight_layout()
        st.pyplot(fig2, use_container_width=True)
        plt.close()

    else:
        st.markdown("""
        <div class="placeholder">
          <div class="ph-title">Fill in the mix composition and click Predict</div>
          <div class="ph-sub">Your predicted strength (MPa), grade, gauge, and feature chart will appear here.</div>
        </div>
        """, unsafe_allow_html=True)

# ── About section ──────────────────────────────────────────────
st.divider()
st.markdown('<div class="section-title">About This Tool</div>', unsafe_allow_html=True)

a1, a2, a3 = st.columns(3)
with a1:
    st.markdown("""
    <div class="about-card">
      <h4>What is MPa?</h4>
      <p>MegaPascal — the standard unit for compressive strength. Higher MPa means stronger concrete. This tool predicts MPa from your mix recipe in under one second.</p>
    </div>
    """, unsafe_allow_html=True)
with a2:
    st.markdown("""
    <div class="about-card">
      <h4>How does the model work?</h4>
      <p>A Random Forest of 200 decision trees, trained on 1,030 real concrete samples. Each tree predicts independently; the average is returned. R&#178; = 0.882, MAE = 3.63 MPa.</p>
    </div>
    """, unsafe_allow_html=True)
with a3:
    st.markdown("""
    <div class="about-card">
      <h4>Strength grades</h4>
      <p>
        Below 20 MPa — Low (non-structural)<br>
        20–40 MPa — Normal (general construction)<br>
        40–60 MPa — High (bridges, high-rise)<br>
        Above 60 MPa — Very High (specialized)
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
