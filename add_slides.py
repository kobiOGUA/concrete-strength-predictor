from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
import os

NAVY     = RGBColor(0x1C,0x29,0x51)
NAVY2    = RGBColor(0x2A,0x41,0x73)
BLUE_ACC = RGBColor(0x2E,0x6D,0xB4)
RED_ACC  = RGBColor(0xAA,0x2E,0x25)
WHITE    = RGBColor(0xFF,0xFF,0xFF)
LIGHT_G  = RGBColor(0xE8,0xE8,0xE8)
NEAR_W   = RGBColor(0xF7,0xF8,0xFA)
MID_G    = RGBColor(0x88,0x88,0x88)
DARK_G   = RGBColor(0x2C,0x2C,0x2C)
CODE_BG  = RGBColor(0x1E,0x1E,0x2E)
CODE_GRN = RGBColor(0x9E,0xCE,0x6A)

BASE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(BASE, "ML_Group5_Concrete_Predictor_v2.pptx")
OUT  = os.path.join(BASE, "ML_Group5_Concrete_Predictor_v3.pptx")

prs   = Presentation(SRC)
BLANK = prs.slide_layouts[6]

def rect(slide,l,t,w,h,fill):
    s=slide.shapes.add_shape(1,Inches(l),Inches(t),Inches(w),Inches(h))
    s.fill.solid();s.fill.fore_color.rgb=fill;s.line.fill.background();return s

def tx(slide,text,l,t,w,h,size=14,bold=False,color=DARK_G,align=PP_ALIGN.LEFT,italic=False):
    b=slide.shapes.add_textbox(Inches(l),Inches(t),Inches(w),Inches(h))
    tf=b.text_frame;tf.word_wrap=True
    p=tf.paragraphs[0];p.alignment=align
    r=p.add_run();r.text=text
    r.font.size=Pt(size);r.font.bold=bold;r.font.color.rgb=color;r.font.italic=italic
    return b

def header(slide,title,sub=None):
    rect(slide,0,0,0.18,7.5,NAVY)
    rect(slide,0.18,0,13.15,1.25,NAVY)
    tx(slide,title,0.5,0.15,12.5,0.75,size=28,bold=True,color=WHITE)
    if sub: tx(slide,sub,0.5,0.88,12.5,0.38,size=12,color=LIGHT_G,italic=True)
    rect(slide,0.18,1.25,13.15,0.045,RED_ACC)

# ══════════════════════════════════════════════════════════════
# SLIDE A — Web App Overview
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl,0,0,13.33,7.5,WHITE)
header(sl,"Step 8  —  Web Application (Streamlit)",
       "Building and deploying a browser-based GUI using only Python")

tx(sl,"Streamlit is a pure-Python library that turns any Python script into a live web application. No HTML, JavaScript, or server setup required.",
   0.5,1.45,12.33,0.5,size=13,color=DARK_G,italic=True)
rect(sl,0.5,2.05,12.33,0.025,LIGHT_G)

# Left
tx(sl,"What app.py does",0.5,2.18,5.9,0.38,size=14,bold=True,color=NAVY)
rect(sl,0.5,2.6,0.05,4.65,BLUE_ACC)
tx(sl,(
    "Loads the saved model and scaler using joblib.\n"
    "(@st.cache_resource ensures they load only once)\n\n"
    "Displays a two-column layout:\n"
    "    Left  — 8 number_input widgets for mix ingredients\n"
    "    Right — prediction result, strength gauge, feature chart\n\n"
    "When the user clicks Predict:\n"
    "    1. Builds a numpy array from the 8 input values\n"
    "    2. Scales it with the saved StandardScaler\n"
    "    3. Calls model.predict() to get the MPa value\n"
    "    4. Classifies result: Low / Normal / High / Very High\n"
    "    5. Renders a strength gauge bar (matplotlib)\n"
    "    6. Renders a feature importance bar chart (matplotlib)\n\n"
    "All plots are generated live for every new prediction."
),0.65,2.6,5.7,4.65,size=12,color=DARK_G)

# Right (code)
tx(sl,"Key code (app.py)",7.1,2.18,5.9,0.38,size=14,bold=True,color=NAVY)
rect(sl,7.1,2.6,5.9,4.65,CODE_BG)
code_text = (
    "import streamlit as st\n"
    "import joblib, numpy as np\n\n"
    "@st.cache_resource\n"
    "def load_model():\n"
    "    model  = joblib.load('model/rf_model.joblib')\n"
    "    scaler = joblib.load('model/scaler.joblib')\n"
    "    return model, scaler\n\n"
    "model, scaler = load_model()\n\n"
    "cement = st.number_input(\n"
    "    'Cement (kg per m3)',\n"
    "    min_value=100.0, max_value=540.0)\n\n"
    "if st.button('Predict'):\n"
    "    arr    = np.array([[cement, ...]])\n"
    "    scaled = scaler.transform(arr)\n"
    "    result = model.predict(scaled)[0]\n"
    "    st.write(f'{result:.2f} MPa')"
)
tx(sl,code_text,7.25,2.68,5.6,4.5,size=10.5,color=CODE_GRN)

# ══════════════════════════════════════════════════════════════
# SLIDE B — Deployment
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl,0,0,13.33,7.5,WHITE)
header(sl,"Deployment  —  Streamlit Community Cloud",
       "Publishing the app publicly for free, directly from the GitHub repository")

tx(sl,"Streamlit Community Cloud reads from a GitHub repository and deploys the app automatically. The model, scaler, and all code are already in the repo.",
   0.5,1.45,12.33,0.45,size=13,color=DARK_G,italic=True)

deploy_steps = [
    ("1","Push all files to GitHub",
     "app.py, requirements.txt, model/, plots/, and all scripts are committed and pushed to:\n"
     "github.com/kobiOGUA/concrete-strength-predictor"),
    ("2","Sign in to Streamlit Cloud",
     "Go to share.streamlit.io and sign in with the GitHub account that owns the repository."),
    ("3","Create a new app",
     "Click New App, select the repository and branch (main), set the main file to app.py, then click Deploy."),
    ("4","App goes live automatically",
     "Streamlit reads requirements.txt, installs libraries, and runs app.py. A public URL is generated.\n"
     "Every future push to GitHub triggers an automatic redeploy — no manual steps."),
]
for i,(num,title,body) in enumerate(deploy_steps):
    y = 2.1 + i*1.26
    bg = NEAR_W if i%2==0 else WHITE
    rect(sl,0.5,y,12.33,1.2,bg)
    rect(sl,0.5,y,1.1,1.2,NAVY)
    tx(sl,str(i+1),0.5,y+0.34,1.1,0.52,size=28,bold=True,color=WHITE,align=PP_ALIGN.CENTER)
    tx(sl,title,1.75,y+0.1,10.9,0.38,size=13,bold=True,color=NAVY)
    tx(sl,body, 1.75,y+0.5,10.9,0.65,size=11,color=DARK_G)

rect(sl,0.5,7.18,12.33,0.28,NAVY)
tx(sl,"Live URL:  https://concrete-strength-predictor.streamlit.app     |     GitHub: github.com/kobiOGUA/concrete-strength-predictor",
   0.6,7.21,12.1,0.24,size=11,color=WHITE,align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════════════════
# SLIDE C — How to use the web app
# ══════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl,0,0,13.33,7.5,WHITE)
header(sl,"How to Use the Web Application",
       "A walkthrough of the browser interface for end users")

tx(sl,"No installation or account required. Open the URL in any browser on any device.",
   0.5,1.45,12.33,0.38,size=13,color=DARK_G,italic=True)
rect(sl,0.5,1.93,12.33,0.025,LIGHT_G)

ui_steps = [
    ("Step 1","Open the app in your browser",
     "Navigate to  https://concrete-strength-predictor.streamlit.app  — works on desktop, tablet, and mobile."),
    ("Step 2","Enter the mix composition",
     "The left panel has eight number input fields — one per ingredient. Each shows its valid range and unit. Type or click the arrows to set your values."),
    ("Step 3","Click Predict Compressive Strength",
     "Press the blue button. The model predicts instantly — no loading time."),
    ("Step 4","Read the result panel",
     "The right panel shows the MPa value, a grade label (Low / Normal / High / Very High), "
     "a colour gauge bar, and a feature importance chart ranking which ingredients affected this prediction most."),
]
for i,(step,title,body) in enumerate(ui_steps):
    y = 2.1 + i*1.27
    rect(sl,0.5,y,1.4,1.2,NAVY)
    tx(sl,step,0.5,y+0.08,1.4,0.35,size=10,bold=True,color=LIGHT_G,align=PP_ALIGN.CENTER)
    tx(sl,str(i+1),0.5,y+0.38,1.4,0.5,size=28,bold=True,color=WHITE,align=PP_ALIGN.CENTER)
    rect(sl,1.95,y,10.9,1.2,NEAR_W if i%2==0 else WHITE)
    rect(sl,1.95,y,0.05,1.2,RED_ACC if i%2==1 else BLUE_ACC)
    tx(sl,title,2.1,y+0.1,10.7,0.38,size=14,bold=True,color=NAVY)
    tx(sl,body, 2.1,y+0.5,10.7,0.65,size=12,color=DARK_G)

rect(sl,0.5,7.2,12.33,0.26,NAVY2)
tx(sl,"The web app runs the same trained model as the local predict.py script — results are identical.",
   0.6,7.23,12.1,0.22,size=11,color=WHITE,align=PP_ALIGN.CENTER)

# ── Save ──────────────────────────────────────────────────────
prs.save(OUT)
print(f"Saved -> {OUT}")
print(f"Total slides: {len(prs.slides)}")
