import streamlit as st
import numpy as np
import pandas as pd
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

# ── Paths & Cached Loaders ─────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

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
FEATURE_LABELS = [
    "Cement (kg/m³)", "Slag (kg/m³)", "Fly Ash (kg/m³)", "Water (kg/m³)",
    "Superplasticizer (kg/m³)", "Coarse Aggregate (kg/m³)",
    "Fine Aggregate (kg/m³)", "Curing Age (days)"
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
    st.session_state["has_predicted"] = False

def apply_preset(preset_dict):
    for k, v in preset_dict.items():
        st.session_state[k] = v
    st.session_state["has_predicted"] = True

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
        padding: 2.0rem 2rem 1.6rem 2rem;
        border-radius: 10px;
        margin-bottom: 1.2rem;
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
        margin-right: 0.4rem;
        color: #DCE9F8 !important;
        border: 1px solid rgba(255,255,255,0.25);
    }

    /* ── Tabs styling ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        border-bottom: 2px solid #D8DCE4;
        margin-bottom: 1rem;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #ECEEF2 !important;
        border-radius: 8px 8px 0 0;
        padding: 0.55rem 1.2rem;
        color: #2C2C2C !important;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1C2951 !important;
        color: #FFFFFF !important;
    }
    .stTabs [aria-selected="true"] p,
    .stTabs [aria-selected="true"] span {
        color: #FFFFFF !important;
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
        padding: 1.6rem 1.5rem;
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
        font-size: 3.3rem;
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
        margin-top: 0.8rem;
        color: #FFFFFF !important;
    }

    /* ── Info & Guide cards (white bg, dark text) ── */
    .info-card {
        background: #FFFFFF;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        border-left: 4px solid #2E6DB4;
        font-size: 0.9rem;
        color: #2C2C2C !important;
        line-height: 1.55;
        margin-bottom: 0.8rem;
    }
    .grade-low    { border-left-color: #C8963E !important; }
    .grade-normal { border-left-color: #1A6B40 !important; }
    .grade-high   { border-left-color: #2057A0 !important; }
    .grade-vhigh  { border-left-color: #9A2520 !important; }

    .guide-card {
        background: #FFFFFF;
        border-radius: 10px;
        padding: 1.4rem 1.6rem;
        border: 1px solid #DCE1EA;
        border-left: 5px solid #1C2951;
        margin-bottom: 1rem;
    }
    .guide-card h3 {
        margin: 0 0 0.5rem 0;
        color: #1C2951 !important;
        font-size: 1.25rem;
    }
    .guide-card p {
        color: #2C2C2C !important;
        font-size: 0.95rem;
        line-height: 1.6;
        margin: 0.3rem 0;
    }

    .trace-step {
        background: #FFFFFF;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        border: 1px solid #E0E4EC;
        margin-bottom: 0.75rem;
    }
    .trace-step h4 {
        margin: 0 0 0.35rem 0;
        color: #1C2951 !important;
        font-size: 0.98rem;
    }
    .trace-step p {
        margin: 0;
        color: #333333 !important;
        font-size: 0.88rem;
        line-height: 1.5;
    }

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

    /* ── Secondary buttons (Presets, Next/Prev) ── */
    .stButton > button[kind="secondary"] {
        background-color: #FFFFFF !important;
        color: #1C2951 !important;
        border: 1px solid #C0C8D4 !important;
        font-weight: 600;
        border-radius: 6px;
    }
    .stButton > button[kind="secondary"]:hover {
        background-color: #E8EEF7 !important;
        border-color: #1C2951 !important;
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
    .stButton > button[kind="primary"] p,
    .stButton > button[kind="primary"] span {
        color: #FFFFFF !important;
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
  <p>Predict concrete strength in MPa from its mix recipe — and explore step-by-step how the ML model works.</p>
  <span class="tag">Machine Learning — Group 5</span>
  <span class="tag">Random Forest Regressor &nbsp;|&nbsp; R&sup2; = 0.882 &nbsp;|&nbsp; MAE = 3.63 MPa</span>
</div>
""", unsafe_allow_html=True)

# ── Main Navigation Tabs ───────────────────────────────────────
tab_predict, tab_guide = st.tabs([
    "1. Predictor & Live Walkthrough",
    "2. Step-by-Step Interactive Project Guide"
])

# ══════════════════════════════════════════════════════════════
# TAB 1: PREDICTOR + LIVE "UNDER THE HOOD" TRACE
# ══════════════════════════════════════════════════════════════
with tab_predict:
    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        st.markdown('<div class="section-title">Quick-Try Example Mixes</div>', unsafe_allow_html=True)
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
            if st.button("High-Strength Bridge", use_container_width=True):
                apply_preset({
                    "cement": 480.0, "slag": 120.0, "fly_ash": 0.0, "water": 145.0,
                    "superplasticizer": 20.0, "coarse_aggregate": 950.0,
                    "fine_aggregate": 750.0, "age": 90
                })
                st.rerun()
        with p3:
            if st.button("Weak / Water-Heavy", use_container_width=True):
                apply_preset({
                    "cement": 150.0, "slag": 0.0, "fly_ash": 0.0, "water": 230.0,
                    "superplasticizer": 0.0, "coarse_aggregate": 1050.0,
                    "fine_aggregate": 850.0, "age": 3
                })
                st.rerun()

        st.markdown('<div class="section-title" style="margin-top:0.8rem;">Mix Composition Inputs</div>', unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            cement = st.number_input(
                "Cement (kg/m³)", min_value=100.0, max_value=540.0,
                step=5.0, key="cement",
                help="Primary binder. Range: 100–540 kg/m³")
            fly_ash = st.number_input(
                "Fly Ash (kg/m³)", min_value=0.0, max_value=200.0,
                step=5.0, key="fly_ash",
                help="Coal residue, reduces water demand. Range: 0–200 kg/m³")
            superplasticizer = st.number_input(
                "Superplasticizer (kg/m³)", min_value=0.0, max_value=32.0,
                step=0.5, key="superplasticizer",
                help="Chemical for workability. Range: 0–32 kg/m³")
            fine_aggregate = st.number_input(
                "Fine Aggregate (kg/m³)", min_value=594.0, max_value=993.0,
                step=10.0, key="fine_aggregate",
                help="Sand. Range: 594–993 kg/m³")

        with c2:
            slag = st.number_input(
                "Slag (kg/m³)", min_value=0.0, max_value=360.0,
                step=5.0, key="slag",
                help="Blast furnace by-product, improves strength. Range: 0–360 kg/m³")
            water = st.number_input(
                "Water (kg/m³)", min_value=120.0, max_value=250.0,
                step=2.0, key="water",
                help="Less water = stronger concrete. Range: 120–250 kg/m³")
            coarse_aggregate = st.number_input(
                "Coarse Aggregate (kg/m³)", min_value=800.0, max_value=1145.0,
                step=10.0, key="coarse_aggregate",
                help="Gravel or crushed stone. Range: 800–1145 kg/m³")
            age = st.number_input(
                "Curing Age (days)", min_value=1, max_value=365,
                step=1, key="age",
                help="Longer curing = stronger. Common values: 1, 7, 14, 28, 56, 90 days")

        st.write("")
        if st.button("Predict Compressive Strength", use_container_width=True, type="primary"):
            st.session_state["has_predicted"] = True

    with right:
        st.markdown('<div class="section-title">Prediction Result</div>', unsafe_allow_html=True)

        if st.session_state["has_predicted"]:
            raw_vals   = [cement, slag, fly_ash, water,
                          superplasticizer, coarse_aggregate, fine_aggregate, age]
            input_arr  = np.array([raw_vals])
            scaled_arr = scaler.transform(input_arr)
            prediction = model.predict(scaled_arr)[0]

            # Individual votes from all 200 decision trees
            tree_votes = np.array([tree.predict(scaled_arr)[0] for tree in model.estimators_])

            if prediction < 20:
                grade, gcls = "Low Strength", "grade-low"
                tip = "Not suitable for structural use. Appropriate for garden walls, footpaths, and non-load-bearing fill."
            elif prediction < 40:
                grade, gcls = "Normal Strength", "grade-normal"
                tip = "Suitable for general construction: houses, schools, offices, and standard infrastructure."
            elif prediction < 60:
                grade, gcls = "High Strength", "grade-high"
                tip = "Suitable for heavy-load structures: bridges, high-rise buildings, and major infrastructure."
            else:
                grade, gcls = "Very High Strength", "grade-vhigh"
                tip = "Specialized structural engineering: dams, industrial floors, and nuclear structures."

            st.markdown(f"""
            <div class="result-box">
              <div class="r-label">Predicted Compressive Strength</div>
              <div class="r-mpa">{prediction:.2f} <span class="r-unit">MPa</span></div>
              <div><span class="r-grade">{grade}</span></div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f'<div class="info-card {gcls}">{tip}</div>', unsafe_allow_html=True)

            # ── Strength gauge ─────────────────────────────────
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

            label_x   = bar_w - 1.5 if bar_w > 12 else bar_w + 1.0
            label_ha  = "right" if bar_w > 12 else "left"
            label_col = "#FFFFFF" if bar_w > 12 else "#1C2951"
            ax.text(label_x, 0, f"{prediction:.1f}",
                    va="center", ha=label_ha, fontsize=9,
                    fontweight="bold", color=label_col, zorder=3)
            ax.set_xlim(0, TOTAL)
            ax.set_ylim(-0.55, 0.7)
            ax.axis("off")
            for lbl, pos in [("0", 0), ("20", 20), ("40", 40), ("60", 60), ("82", 82)]:
                ax.text(pos, -0.44, lbl, va="top", ha="center", fontsize=7.5, color="#555555")
            for lbl, pos in [("Low", 10), ("Normal", 30), ("High", 50), ("V.High", 71)]:
                ax.text(pos, 0.46, lbl, ha="center", fontsize=7, color="#666666")
            plt.tight_layout(pad=0)
            st.pyplot(fig, use_container_width=True)
            plt.close()

            # ── Feature importance chart ───────────────────────
            st.markdown('<div class="section-title" style="margin-top:0.9rem;">What Influences Predictions Most</div>',
                        unsafe_allow_html=True)
            fi    = model.feature_importances_
            idx   = np.argsort(fi)
            top_i = int(np.argmax(fi))
            bar_colors = ["#AA3528" if i == top_i else "#1C2951" for i in idx]

            fig2, ax2 = plt.subplots(figsize=(5.5, 2.5))
            fig2.patch.set_facecolor("#F7F8FA")
            ax2.set_facecolor("#F7F8FA")
            ax2.barh([FEATURE_NAMES[i] for i in idx], [fi[i] for i in idx], color=bar_colors)
            ax2.set_xlabel("Importance score", fontsize=8, color="#555555")
            ax2.tick_params(axis="both", labelsize=8, colors="#333333")
            ax2.spines[["top", "right", "left"]].set_visible(False)
            ax2.spines["bottom"].set_color("#CCCCCC")
            plt.tight_layout()
            st.pyplot(fig2, use_container_width=True)
            plt.close()

        else:
            st.markdown("""
            <div class="placeholder">
              <div class="ph-title">Pick an example mix or enter your own numbers, then click Predict</div>
              <div class="ph-sub">You will get the predicted MPa strength, grade, and a live step-by-step trace of how the model calculated it.</div>
            </div>
            """, unsafe_allow_html=True)

    # ── Live "Under the Hood" Step-by-Step Trace ───────────────
    if st.session_state["has_predicted"]:
        st.divider()
        st.markdown('<div class="section-title">Live Walkthrough: How Your Prediction Was Calculated</div>',
                    unsafe_allow_html=True)

        t1, t2, t3 = st.columns(3, gap="medium")

        with t1:
            st.markdown("""
            <div class="trace-step">
              <h4>Step A — Scaling Your Inputs</h4>
              <p>Before the model sees your numbers, <strong>StandardScaler</strong> converts each one to how many standard deviations it is above (+) or below (-) the training average. This keeps big numbers (Cement ~300) from overpowering small ones (Superplasticizer ~10).</p>
            </div>
            """, unsafe_allow_html=True)
            scale_df = pd.DataFrame({
                "Ingredient": ["Cement", "Slag", "Fly Ash", "Water", "Superplast.", "Coarse Agg.", "Fine Agg.", "Age"],
                "Your Input": [round(float(v), 1) for v in raw_vals],
                "Scaled (z)": [round(float(z), 2) for z in scaled_arr[0]],
            })
            st.dataframe(scale_df, use_container_width=True, hide_index=True, height=318)

        with t2:
            st.markdown(f"""
            <div class="trace-step">
              <h4>Step B — 200 Decision Trees Vote</h4>
              <p>Our <strong>Random Forest</strong> is a team of 200 independent decision trees. Each tree looks at your scaled recipe and makes its own guess. The final answer (<strong>{prediction:.2f} MPa</strong>) is the exact average of all 200 votes.</p>
            </div>
            """, unsafe_allow_html=True)

            fig3, ax3 = plt.subplots(figsize=(4.5, 2.7))
            fig3.patch.set_facecolor("#FFFFFF")
            ax3.set_facecolor("#FFFFFF")
            ax3.hist(tree_votes, bins=18, color="#2E4A7A", edgecolor="white", alpha=0.88)
            ax3.axvline(prediction, color="#AA2E25", linestyle="--", linewidth=2,
                        label=f"Average = {prediction:.2f} MPa")
            ax3.set_title("Distribution of All 200 Tree Votes", fontsize=9.5, color="#1C2951", fontweight="bold")
            ax3.set_xlabel("Predicted Strength (MPa)", fontsize=8, color="#555555")
            ax3.set_ylabel("Number of Trees", fontsize=8, color="#555555")
            ax3.tick_params(labelsize=8, colors="#333333")
            ax3.legend(fontsize=8)
            ax3.spines[["top", "right"]].set_visible(False)
            plt.tight_layout()
            st.pyplot(fig3, use_container_width=True)
            plt.close()

            st.caption(f"Lowest tree vote: {tree_votes.min():.1f} MPa  |  Highest tree vote: {tree_votes.max():.1f} MPa")

        with t3:
            st.markdown(f"""
            <div class="trace-step">
              <h4>Step C — Final Classification</h4>
              <p>The averaged prediction of <strong>{prediction:.2f} MPa</strong> is matched against standard concrete strength grades to tell you what the mix can safely be used for.</p>
            </div>
            """, unsafe_allow_html=True)
            grade_table = pd.DataFrame({
                "Range (MPa)": ["Below 20", "20 to 40", "40 to 60", "Above 60"],
                "Grade": ["Low", "Normal", "High", "Very High"],
                "Typical Use": ["Fill, footpaths", "Houses, offices", "Bridges, towers", "Dams, heavy eng."],
                "Yours": [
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
    st.markdown('<div class="section-title">Interactive Project Walkthrough (7 Steps)</div>', unsafe_allow_html=True)

    STEP_TITLES = [
        "Step 1: Load the Data",
        "Step 2: Explore Data (EDA)",
        "Step 3: Split & Scale",
        "Step 4: Train Random Forest",
        "Step 5: Evaluate Accuracy",
        "Step 6: Save & Deploy",
        "Step 7: Group 5 Credits",
    ]

    # Step navigation bar
    nav1, nav2, nav3 = st.columns([1, 3, 1])
    with nav1:
        if st.button("← Previous Step", use_container_width=True,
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
        if st.button("Next Step →", use_container_width=True,
                     disabled=(st.session_state["guide_step"] >= 7)):
            st.session_state["guide_step"] += 1
            st.rerun()

    step = st.session_state["guide_step"]
    st.progress(step / 7.0, text=f"Step {step} of 7 — {STEP_TITLES[step - 1]}")

    # ── STEP 1 ─────────────────────────────────────────────────
    if step == 1:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 1 — Loading the Concrete Dataset</h3>
          <p><strong>What happens:</strong> We start with 1,030 real laboratory concrete mix records stored in <code>concrete_data.csv</code>. Using <strong>pandas</strong>, Python reads this file into a table called a <em>DataFrame</em> (just like an Excel sheet inside code).</p>
          <p><strong>Why we do it:</strong> Before a computer can learn patterns, it needs clean historical examples. Each row is one concrete batch: 8 ingredients + how many days it cured + the measured strength in MPa.</p>
        </div>
        """, unsafe_allow_html=True)

        g1, g2 = st.columns([1, 1.2])
        with g1:
            st.markdown("**Code in `model.py`:**")
            st.code("""import pandas as pd

df = pd.read_csv("concrete_data.csv")
print(df.shape)       # (1030, 9)
print(df.isnull().sum().sum())  # 0 missing values""", language="python")
            st.info("Zero missing values were found across all 1,030 rows and 9 columns.")
        with g2:
            st.markdown("**Live preview of the actual dataset (first 8 rows):**")
            st.dataframe(df_data.head(8), use_container_width=True, hide_index=True)

    # ── STEP 2 ─────────────────────────────────────────────────
    elif step == 2:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 2 — Exploratory Data Analysis (EDA)</h3>
          <p><strong>What happens:</strong> We draw charts using <strong>Matplotlib</strong> and <strong>NumPy</strong> to inspect the data before building any model.</p>
          <p><strong>Key discovery:</strong> Concrete gets stronger with more <strong>Cement</strong> and longer <strong>Curing Age</strong>, and gets <em>weaker</em> when too much <strong>Water</strong> is added.</p>
        </div>
        """, unsafe_allow_html=True)

        chart_choice = st.radio(
            "Choose a chart from the training run to inspect:",
            ["Strength Distribution Histogram", "Feature Correlation Heatmap"],
            horizontal=True,
        )
        c_img, c_txt = st.columns([1.3, 1])
        if chart_choice == "Strength Distribution Histogram":
            with c_img:
                st.image(os.path.join(BASE_DIR, "plots", "strength_distribution.png"), use_container_width=True)
            with c_txt:
                st.markdown("""
                <div class="info-card">
                  <strong>How to read this chart:</strong><br><br>
                  Each bar counts how many concrete samples fall into that strength range. The red dashed line marks the average strength (~37 MPa). Most samples sit between 20 and 55 MPa, forming a clean bell-shaped curve.
                </div>
                """, unsafe_allow_html=True)
        else:
            with c_img:
                st.image(os.path.join(BASE_DIR, "plots", "correlation_heatmap.png"), use_container_width=True)
            with c_txt:
                st.markdown("""
                <div class="info-card">
                  <strong>How to read this heatmap:</strong><br><br>
                  Numbers go from <strong>-1.0</strong> (blue, opposite direction) to <strong>+1.0</strong> (red, same direction).<br><br>
                  &bull; <strong>Cement (+):</strong> More cement = stronger concrete.<br>
                  &bull; <strong>Age (+):</strong> Longer curing = stronger concrete.<br>
                  &bull; <strong>Water (-):</strong> Excess water weakens concrete.
                </div>
                """, unsafe_allow_html=True)

    # ── STEP 3 ─────────────────────────────────────────────────
    elif step == 3:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 3 — Splitting (80/20) and Scaling Features</h3>
          <p><strong>1. Train/Test Split:</strong> We hide 20% of the data (206 samples) in a vault as an exam, and let the model study only the other 80% (824 samples).</p>
          <p><strong>2. Feature Scaling (StandardScaler):</strong> Cement is ~300 kg/m³ while Superplasticizer is ~6 kg/m³. Scaling converts all features to the same scale (mean = 0, std = 1) so bigger numbers don't unfairly dominate.</p>
        </div>
        """, unsafe_allow_html=True)

        s1, s2 = st.columns(2)
        with s1:
            st.code("""from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42
)

scaler = StandardScaler()
X_train = scaler.fit_transform(X_train) # learn scale from train ONLY
X_test  = scaler.transform(X_test)      # apply same scale to test""", language="python")
        with s2:
            st.markdown("""
            <div class="info-card grade-normal">
              <strong>Why we never fit the scaler on Test data:</strong><br><br>
              If the scaler peeks at the 206 test samples, that's called <em>data leakage</em> — like letting a student see the exam questions before studying. Fitting only on <code>X_train</code> keeps the test score honest.
            </div>
            """, unsafe_allow_html=True)

    # ── STEP 4 ─────────────────────────────────────────────────
    elif step == 4:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 4 — Training the Random Forest Regressor</h3>
          <p><strong>What is a Random Forest?</strong> Imagine asking 200 different civil engineers to estimate concrete strength, where each engineer looks at slightly different past examples, and then averaging all 200 answers. That is a Random Forest!</p>
          <p><strong>Why not simple Linear Regression?</strong> Concrete ingredients interact in non-linear ways (for example, water + cement ratio matters more than either alone). Decision trees capture these curves naturally.</p>
        </div>
        """, unsafe_allow_html=True)

        st.code("""from sklearn.ensemble import RandomForestRegressor

model = RandomForestRegressor(
    n_estimators=200,   # build 200 decision trees
    max_depth=None,     # let trees learn full detail
    random_state=42,    # same reproducible result every run
    n_jobs=-1           # use all CPU cores for speed
)
model.fit(X_train, y_train)""", language="python")

    # ── STEP 5 ─────────────────────────────────────────────────
    elif step == 5:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 5 — Evaluating Model Accuracy</h3>
          <p><strong>What happens:</strong> We give the trained model the 206 unseen test mixes and compare its guesses against the real lab-measured strengths.</p>
        </div>
        """, unsafe_allow_html=True)

        m1, m2, m3 = st.columns(3)
        m1.metric("R² Score (Accuracy)", "0.8820", "88.2% variance explained")
        m2.metric("Mean Absolute Error (MAE)", "3.63 MPa", "Avg error on 2–82 MPa scale")
        m3.metric("Root Mean Squared Error", "4.55 MPa", "Close to MAE = no huge outliers")

        p_left, p_right = st.columns(2)
        with p_left:
            st.image(os.path.join(BASE_DIR, "plots", "actual_vs_predicted.png"),
                     caption="Dots near the red dashed line = accurate predictions", use_container_width=True)
        with p_right:
            st.image(os.path.join(BASE_DIR, "plots", "feature_importance.png"),
                     caption="Cement, Age, and Water drive predictions most", use_container_width=True)

    # ── STEP 6 ─────────────────────────────────────────────────
    elif step == 6:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 6 — Saving, Deploying & Reusing the Model</h3>
          <p><strong>Saving with joblib:</strong> Training takes time, so we save <code>rf_model.joblib</code> and <code>scaler.joblib</code> to disk. Both <code>predict.py</code> (CLI) and <code>app.py</code> (this Streamlit website) load those saved files in milliseconds.</p>
          <p><strong>Deploying online:</strong> The code is pushed to GitHub (<code>kobiOGUA/concrete-strength-predictor</code>) and connected to Streamlit Community Cloud, which hosts this interactive web app for free.</p>
        </div>
        """, unsafe_allow_html=True)

        st.code("""# Saved once by model.py:
joblib.dump(model,  "model/rf_model.joblib")
joblib.dump(scaler, "model/scaler.joblib")

# Loaded instantly by app.py & predict.py:
model  = joblib.load("model/rf_model.joblib")
scaler = joblib.load("model/scaler.joblib")""", language="python")

    # ── STEP 7 ─────────────────────────────────────────────────
    elif step == 7:
        st.markdown("""
        <div class="guide-card">
          <h3>Step 7 — Machine Learning Group 5 Contributions</h3>
          <p>Every member of Group 5 owned a specific part of the pipeline, from data acquisition to deployment and documentation.</p>
        </div>
        """, unsafe_allow_html=True)

        credits_df = pd.DataFrame([
            ("Nnamdi-Ebilah Emmanuel Chimela", "Dataset & EDA", "Sourced UCI dataset, loaded with pandas, ran describe() & missing checks, built strength distribution histogram."),
            ("Nwachi-Nobert Albert Chisom", "Preprocessing & Scaling", "Implemented 80/20 train_test_split and StandardScaler (fit on train only to prevent data leakage)."),
            ("Obi David Chinecherem", "Model Selection & Training", "Selected RandomForestRegressor (200 trees), tuned parameters, and trained on scaled data."),
            ("Odewunmi Ayanfeoluwa", "Evaluation & Metrics", "Computed R² (0.882), MAE (3.63), RMSE (4.55) and built Actual vs Predicted scatter plot."),
            ("Ogbolu Chietomgi Ifeoma Esther", "Model Serialization", "Implemented joblib saving/loading of model, scaler, and feature names with error handling."),
            ("Oguadinma Kobichukwura", "Correlation Heatmap & Web GUI", "Built matplotlib correlation heatmap and the Streamlit web app (app.py) with live charts."),
            ("Ogunade Ibukunoluwa Solomon", "Feature Importance Chart", "Extracted model.feature_importances_ and plotted ranked bar chart with annotations."),
            ("Ojo Inioluwa Joel", "CLI Predictor (predict.py)", "Built predict.py with editable input block, scaling, prediction, and strength grading."),
            ("Okafor Chikamso Praise", "Docs, Structure & Deployment", "Organised folders, portable paths, requirements.txt, USER_GUIDE.md, and PROJECT_BREAKDOWN.md."),
        ], columns=["Team Member", "Role", "What They Built & How"])
        st.dataframe(credits_df, use_container_width=True, hide_index=True)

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
