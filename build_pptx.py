from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
import os

# ── Palette ─────────────────────────────────────────────────────
NAVY        = RGBColor(0x1C, 0x29, 0x51)
NAVY2       = RGBColor(0x2A, 0x41, 0x73)
BLUE_ACC    = RGBColor(0x2E, 0x6D, 0xB4)
RED_ACC     = RGBColor(0xAA, 0x2E, 0x25)
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
NEAR_WHITE  = RGBColor(0xF7, 0xF8, 0xFA)
LIGHT_GRAY  = RGBColor(0xE8, 0xE8, 0xE8)
MID_GRAY    = RGBColor(0x88, 0x88, 0x88)
DARK_GRAY   = RGBColor(0x2C, 0x2C, 0x2C)
CODE_BG     = RGBColor(0x1E, 0x1E, 0x2E)
CODE_GREEN  = RGBColor(0x9E, 0xCE, 0x6A)

BASE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(BASE, "ML_Group5_Concrete_Predictor_v2.pptx")

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

# ── Primitives ───────────────────────────────────────────────────

def rect(slide, l, t, w, h, fill, line=False):
    s = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = fill
    if not line: s.line.fill.background()
    return s

def tx(slide, text, l, t, w, h, size=14, bold=False,
       color=DARK_GRAY, align=PP_ALIGN.LEFT, italic=False):
    b = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = b.text_frame; tf.word_wrap = True
    p  = tf.paragraphs[0]; p.alignment = align
    r  = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold
    r.font.color.rgb = color; r.font.italic = italic
    return b

def tx_lines(slide, lines, l, t, w, h, size=13, color=DARK_GRAY, bold_idx=None):
    b = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = b.text_frame; tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(3)
        r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.color.rgb = color
        r.font.bold = (bold_idx is not None and i in bold_idx)
    return b

def header(slide, title, sub=None):
    """Standard header: left navy bar + title line."""
    rect(slide, 0, 0, 0.18, 7.5, NAVY)
    rect(slide, 0.18, 0, 13.15, 1.25, NAVY)
    tx(slide, title, 0.5, 0.15, 12.5, 0.75,
       size=28, bold=True, color=WHITE)
    if sub:
        tx(slide, sub, 0.5, 0.88, 12.5, 0.38,
           size=12, color=LIGHT_GRAY, italic=True)
    rect(slide, 0.18, 1.25, 13.15, 0.045, RED_ACC)

def divider(slide, y):
    rect(slide, 0.5, y, 12.33, 0.025, LIGHT_GRAY)

def two_col(slide, left_title, left_body, right_title, right_body,
            top=1.45, height=5.75, fs=12):
    """Simple two-column text layout."""
    # Left
    tx(slide, left_title,  0.5, top,       6.0, 0.4,  size=14, bold=True, color=NAVY)
    rect(slide, 0.5, top+0.42, 0.04, height-0.5, BLUE_ACC)
    tx(slide, left_body,   0.65, top+0.42, 5.75, height-0.5, size=fs, color=DARK_GRAY)
    # Right
    tx(slide, right_title, 7.0, top,       5.9, 0.4,  size=14, bold=True, color=NAVY)
    rect(slide, 7.0, top+0.42, 0.04, height-0.5, RED_ACC)
    tx(slide, right_body,  7.15, top+0.42, 5.7, height-0.5, size=fs, color=DARK_GRAY)

def contributor(slide, name, role, what, how, num, total):
    rect(slide, 0, 0, 13.33, 7.5, WHITE)
    # Top bar
    rect(slide, 0, 0, 13.33, 1.55, NAVY)
    rect(slide, 0, 1.55, 13.33, 0.045, RED_ACC)
    tx(slide, f"Contributor  {num} / {total}", 0.5, 0.08, 12.5, 0.32,
       size=11, color=LIGHT_GRAY)
    tx(slide, name,  0.5, 0.35, 12.5, 0.65, size=26, bold=True, color=WHITE)
    tx(slide, role,  0.5, 1.0,  12.5, 0.45, size=13, color=LIGHT_GRAY, italic=True)
    # Two columns
    tx(slide, "WHAT THEY DID",  0.5, 1.72, 6.0, 0.35,
       size=10, bold=True, color=MID_GRAY)
    rect(slide, 0.5, 2.1, 0.04, 5.15, BLUE_ACC)
    tx(slide, what, 0.65, 2.1, 5.9, 5.15, size=12, color=DARK_GRAY)
    divider(slide, 2.0)

    tx(slide, "HOW THEY DID IT", 7.0, 1.72, 6.0, 0.35,
       size=10, bold=True, color=MID_GRAY)
    rect(slide, 7.0, 2.1, 0.04, 5.15, RED_ACC)
    tx(slide, how, 7.15, 2.1, 5.9, 5.15, size=12, color=DARK_GRAY)
    # Footer rule
    rect(slide, 0.5, 7.3, 12.33, 0.025, LIGHT_GRAY)
    tx(slide, "ML Group 5  —  Concrete Compressive Strength Predictor",
       0.5, 7.33, 12.33, 0.2, size=9, color=MID_GRAY)

# ════════════════════════════════════════════════════════════════
# SLIDE 1  —  TITLE
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, NAVY)
rect(sl, 0, 0, 0.3, 7.5, RED_ACC)
rect(sl, 0.3, 4.3, 13.03, 0.03, RGBColor(0x55,0x55,0x77))

tx(sl, "MACHINE LEARNING  —  GROUP 5",
   1.0, 1.1, 11.3, 0.5, size=13, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)
tx(sl, "Concrete Compressive\nStrength Predictor",
   1.0, 1.65, 11.3, 2.2, size=42, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
tx(sl, "Predicting concrete strength from mix composition using Machine Learning",
   1.0, 3.75, 11.3, 0.5, size=15, color=LIGHT_GRAY, align=PP_ALIGN.CENTER, italic=True)

names = [
    "Nnamdi-Ebilah Emmanuel Chimela         Nwachi-Nobert Albert Chisom         Obi David Chinecherem",
    "Odewunmi Ayanfeoluwa         Ogbolu Chietomgi Ifeoma Esther         Oguadinma Kobichukwura",
    "Ogunade Ibukunoluwa Solomon         Ojo Inioluwa Joel         Okafor Chikamso Praise",
]
for i, n in enumerate(names):
    tx(sl, n, 1.0, 4.65 + i*0.62, 11.3, 0.55,
       size=12, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

tx(sl, "github.com/kobiOGUA/concrete-strength-predictor",
   1.0, 6.65, 11.3, 0.4, size=12, color=RGBColor(0x9B,0xC4,0xE8),
   align=PP_ALIGN.CENTER)

# ════════════════════════════════════════════════════════════════
# SLIDE 2  —  WHAT IS COMPRESSIVE STRENGTH
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "What is Concrete Compressive Strength?",
       "Understanding what we are trying to predict — in plain language")

tx(sl, "Compressive strength is a measure of how much pushing (squeezing) force a concrete sample can withstand before it cracks or fails. It is measured in MPa — MegaPascals. The higher the number, the stronger the concrete.",
   0.5, 1.45, 12.33, 0.75, size=14, color=DARK_GRAY)
divider(sl, 2.3)

grades = [
    ("Below 20 MPa",  "Low Strength",       "Garden walls, pavements, non-structural fill. Not safe for load-bearing use."),
    ("20 to 40 MPa",  "Normal Strength",    "Houses, schools, offices and general construction. The most common range."),
    ("40 to 60 MPa",  "High Strength",      "Bridges, high-rise buildings, heavy infrastructure projects."),
    ("Above 60 MPa",  "Very High Strength", "Dams, nuclear structures and specialized engineering applications."),
]
colors = [RGBColor(0xE8,0xF0,0xFB), NEAR_WHITE, RGBColor(0xE8,0xF0,0xFB), NEAR_WHITE]
for i, (rng, grade, desc) in enumerate(grades):
    y = 2.45 + i * 1.17
    rect(sl, 0.5, y, 12.33, 1.1, colors[i])
    rect(sl, 0.5, y, 0.06, 1.1, BLUE_ACC if i < 2 else RED_ACC)
    tx(sl, rng,   0.72, y+0.08, 2.5,  0.35, size=12, bold=True,  color=NAVY)
    tx(sl, grade, 0.72, y+0.44, 2.5,  0.35, size=11, color=MID_GRAY, italic=True)
    tx(sl, desc,  3.4,  y+0.15, 9.2,  0.75, size=13, color=DARK_GRAY)

tx(sl, "Our goal: predict this strength before concrete is mixed — using only the ingredient quantities.",
   0.5, 7.12, 12.33, 0.35, size=12, bold=True, color=NAVY, italic=True)

# ════════════════════════════════════════════════════════════════
# SLIDE 3  —  WHY MACHINE LEARNING
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "Why Use Machine Learning?",
       "The conventional approach versus the predictive approach")

# Left — old way
rect(sl, 0.5, 1.45, 5.9, 5.75, NEAR_WHITE)
rect(sl, 0.5, 1.45, 5.9, 0.42, LIGHT_GRAY)
tx(sl, "Traditional Method", 0.65, 1.52, 5.6, 0.32,
   size=13, bold=True, color=DARK_GRAY)
old = (
    "1.  Mix the concrete batch.\n"
    "2.  Cast sample cylinders.\n"
    "3.  Wait 28 days for curing.\n"
    "4.  Crush samples in a lab to measure strength.\n"
    "5.  If too weak — discard the batch and start again.\n\n"
    "Time required:   28 days minimum\n"
    "Cost:            Wasted materials and labour\n"
    "Main problem:    By the time you know the result,\n"
    "                 it is already too late to fix it."
)
tx(sl, old, 0.7, 2.0, 5.5, 5.0, size=13, color=DARK_GRAY)

# VS
tx(sl, "vs", 6.55, 3.9, 0.9, 0.7, size=28, bold=True,
   color=MID_GRAY, align=PP_ALIGN.CENTER)

# Right — ML way
rect(sl, 7.0, 1.45, 5.9, 5.75, NEAR_WHITE)
rect(sl, 7.0, 1.45, 5.9, 0.42, NAVY)
tx(sl, "Machine Learning Approach", 7.15, 1.52, 5.6, 0.32,
   size=13, bold=True, color=WHITE)
new = (
    "1.  Enter the concrete recipe (ingredient quantities).\n"
    "2.  The trained model predicts strength in under a second.\n"
    "3.  Adjust the recipe if the prediction is too low.\n"
    "4.  Mix only when the predicted strength meets requirements.\n\n"
    "Time required:   Less than one second\n"
    "Cost:            Free after the model is trained\n"
    "Main benefit:    Problems are caught and fixed before\n"
    "                 a single kilogram of concrete is mixed."
)
tx(sl, new, 7.15, 2.0, 5.6, 5.0, size=13, color=DARK_GRAY)

# ════════════════════════════════════════════════════════════════
# SLIDE 4  —  WHAT WE BUILT
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "What We Built",
       "An end-to-end machine learning pipeline — from raw data to a usable prediction tool")

items = [
    ("Dataset",             "1,030 real concrete mix records with 8 measured ingredients and a known compressive strength. Stored as concrete_data.csv."),
    ("model.py",            "Full training pipeline: loads the dataset, runs exploratory analysis, splits and scales the data, trains the model, evaluates it, and saves all outputs."),
    ("predict.py",          "User-facing script. The user edits ingredient values at the top of the file, runs it, and receives a predicted strength and classification instantly."),
    ("4 Plots",             "Charts saved to the plots/ folder: strength distribution, correlation heatmap, actual-vs-predicted scatter, and feature importance ranking."),
    ("USER_GUIDE.md",       "Plain-language guide covering installation, running model.py, using predict.py, understanding inputs and results, and reading the charts."),
    ("PROJECT_BREAKDOWN.md","Technical documentation: each pipeline step explained with code snippets, plus individual credit for all nine contributors."),
    ("GitHub Repository",   "Public repository at github.com/kobiOGUA/concrete-strength-predictor — contains all code, data, saved model, plots, and documentation."),
]
for i, (label, desc) in enumerate(items):
    row, col = divmod(i, 2)
    if i == 6:
        x, w = 3.1, 7.1
    else:
        x = 0.5 + col * 6.6
        w = 6.3
    y = 1.52 + row * 1.42
    rect(sl, x, y, w, 1.3, NEAR_WHITE)
    rect(sl, x, y, 0.05, 1.3, BLUE_ACC if col == 0 else RED_ACC)
    tx(sl, label, x+0.18, y+0.1, w-0.25, 0.38, size=13, bold=True, color=NAVY)
    tx(sl, desc,  x+0.18, y+0.5, w-0.25, 0.75, size=11, color=DARK_GRAY)

# ════════════════════════════════════════════════════════════════
# SLIDE 5  —  THE DATASET
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "The Dataset",
       "Source: UCI Machine Learning Repository — Concrete Compressive Strength (I-Cheng Yeh, 1998)")

tx(sl, "1,030 samples     8 input features     1 output target",
   0.5, 1.4, 12.33, 0.42, size=16, bold=True, color=NAVY)
divider(sl, 1.9)

col_xs = [0.5, 2.85, 8.3, 9.9, 11.3]
col_ws = [2.3, 5.4,  1.5, 1.35, 1.95]
hdrs   = ["Feature", "Description", "Unit", "Min", "Max"]
rows_data = [
    ["cement",           "Cement — primary binder, determines base strength",         "kg/m3", "102", "540"],
    ["slag",             "Blast furnace slag — improves long-term durability",         "kg/m3", "0",   "359"],
    ["fly_ash",          "Fly ash — reduces water demand, adds pozzolanic activity",   "kg/m3", "0",   "200"],
    ["water",            "Water — activates cement; excess water weakens the mix",     "kg/m3", "122", "247"],
    ["superplasticizer", "Chemical admixture — improves workability without water",    "kg/m3", "0",   "32"],
    ["coarse_aggregate", "Gravel or crushed stone — structural bulk filler",           "kg/m3", "801", "1145"],
    ["fine_aggregate",   "Sand — fills voids between coarse aggregate particles",      "kg/m3", "594", "993"],
    ["age",              "Curing age — longer curing produces higher strength",        "days",  "1",   "365"],
]
row_h = 0.6
header_y = 2.0
for ci, (hdr, cw, cx) in enumerate(zip(hdrs, col_ws, col_xs)):
    rect(sl, cx, header_y, cw - 0.04, row_h, NAVY)
    tx(sl, hdr, cx+0.08, header_y+0.14, cw-0.14, row_h-0.2,
       size=11, bold=True, color=WHITE)
for ri, row in enumerate(rows_data):
    bg = NEAR_WHITE if ri % 2 == 0 else WHITE
    for ci, (cell, cw, cx) in enumerate(zip(row, col_ws, col_xs)):
        rect(sl, cx, header_y+(ri+1)*row_h, cw-0.04, row_h, bg)
        tx(sl, cell, cx+0.08, header_y+(ri+1)*row_h+0.13,
           cw-0.14, row_h-0.18, size=10, color=DARK_GRAY)

tx(sl, "Target output:  strength  —  compressive strength in MPa (MegaPascals)",
   0.5, 7.12, 12.33, 0.33, size=12, bold=True, color=NAVY)

# ════════════════════════════════════════════════════════════════
# SLIDE 6  —  PIPELINE OVERVIEW
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "The Machine Learning Pipeline",
       "Seven sequential steps from raw CSV file to working prediction tool")

steps = [
    ("1", "Load Data",    "Read CSV into\na pandas DataFrame"),
    ("2", "EDA",          "Statistics,\ncorrelation, charts"),
    ("3", "Preprocess",   "80/20 split,\nStandardScaler"),
    ("4", "Train Model",  "Fit Random\nForest (200 trees)"),
    ("5", "Evaluate",     "R2, MAE, RMSE\non test set"),
    ("6", "Save Model",   "joblib dumps\nmodel + scaler"),
    ("7", "Predict",      "User edits inputs,\ngets MPa result"),
]
bw = 1.65
for i, (num, title, desc) in enumerate(steps):
    x = 0.3 + i * 1.86
    rect(sl, x, 1.5, bw, 0.52, NAVY)
    tx(sl, f"Step {num}", x+0.07, 1.57, bw-0.1, 0.38,
       size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    rect(sl, x, 2.02, bw, 2.3, NEAR_WHITE)
    rect(sl, x, 2.02, bw, 0.03, RED_ACC)
    tx(sl, title, x+0.07, 2.08, bw-0.1, 0.4,
       size=12, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    tx(sl, desc,  x+0.07, 2.52, bw-0.1, 1.7,
       size=11, color=DARK_GRAY, align=PP_ALIGN.CENTER)
    if i < 6:
        tx(sl, ">", x+bw, 2.7, 0.21, 0.4,
           size=16, bold=True, color=MID_GRAY, align=PP_ALIGN.CENTER)

divider(sl, 4.55)
tx(sl, "Libraries used in this project:", 0.5, 4.68, 3.5, 0.35,
   size=12, bold=True, color=NAVY)
libs = [
    ("pandas",      "Dataset loading and manipulation"),
    ("numpy",       "Numerical arrays and maths"),
    ("matplotlib",  "All charts and visualisations"),
    ("sklearn",     "Splitting, scaling, model, metrics"),
    ("joblib",      "Saving and loading trained model"),
]
for i, (lib, desc) in enumerate(libs):
    x = 0.5 + i * 2.55
    rect(sl, x, 5.1, 2.4, 2.2, NEAR_WHITE)
    rect(sl, x, 5.1, 2.4, 0.04, BLUE_ACC)
    tx(sl, lib,  x+0.12, 5.18, 2.2, 0.38, size=12, bold=True, color=NAVY)
    tx(sl, desc, x+0.12, 5.6,  2.2, 1.6,  size=11, color=DARK_GRAY)

# ════════════════════════════════════════════════════════════════
# SLIDE 7  —  STEP 1 LOAD DATA
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "Step 1 — Loading the Data",
       "Reading and inspecting the dataset with pandas")

rect(sl, 0.5, 1.45, 7.6, 3.6, CODE_BG)
code = (
    "import pandas as pd\n\n"
    "# Read the CSV file into a DataFrame\n"
    "df = pd.read_csv('concrete_data.csv')\n\n"
    "# Shape: (rows, columns)\n"
    "print(df.shape)       #  (1030, 9)\n\n"
    "# First five rows\n"
    "print(df.head())\n\n"
    "# Statistical summary\n"
    "print(df.describe())"
)
tx(sl, code, 0.65, 1.6, 7.3, 3.3, size=12, color=CODE_GREEN)

tx(sl, "What each line does:", 8.4, 1.45, 4.7, 0.35, size=13, bold=True, color=NAVY)
explain = (
    "pd.read_csv()\n"
    "   Reads the file and stores it as a table (DataFrame) — rows are concrete samples, columns are features.\n\n"
    "df.shape\n"
    "   Returns (1030, 9) — confirming 1,030 samples and 9 columns.\n\n"
    "df.head()\n"
    "   Displays the first five rows so we can verify the data looks correct.\n\n"
    "df.describe()\n"
    "   Computes min, max, mean, and standard deviation for every column — a first statistical check."
)
tx(sl, explain, 8.4, 1.88, 4.7, 4.5, size=12, color=DARK_GRAY)

divider(sl, 5.2)
tx(sl, "A DataFrame is the standard data structure in pandas. Think of it as a spreadsheet that lives inside Python.",
   0.5, 5.3, 12.33, 0.5, size=13, color=NAVY, italic=True)

rect(sl, 0.5, 5.9, 12.33, 1.45, NEAR_WHITE)
tx(sl, "Sample output from df.head():", 0.65, 5.98, 5.0, 0.3, size=11, bold=True, color=NAVY)
sample = "   cement   slag  fly_ash  water  superplasticizer  coarse_agg  fine_agg  age  strength\n0   269.1   59.0     47.1  175.3               8.4      1038.0     802.0   90     35.29\n1   317.6   81.5     63.6  178.2               5.3       997.0     748.0  180     38.15"
tx(sl, sample, 0.65, 6.3, 12.0, 1.0, size=10, color=DARK_GRAY)

# ════════════════════════════════════════════════════════════════
# SLIDE 8  —  STEP 2 EDA
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "Step 2 — Exploratory Data Analysis",
       "Understanding the data visually before training the model")

tx(sl, "EDA means examining the data with statistics and charts to find patterns, spot problems, and understand what matters most.",
   0.5, 1.45, 12.33, 0.45, size=13, color=DARK_GRAY, italic=True)
divider(sl, 2.0)

two_col(sl,
    "Chart 1 — Strength Distribution",
    (
        "A histogram of all 1,030 strength values.\n\n"
        "What it shows:\n"
        "    - Most samples fall between 25 and 50 MPa\n"
        "    - The distribution is roughly bell-shaped\n"
        "    - A red dashed line marks the mean (~37 MPa)\n\n"
        "Code:\n"
        "   plt.hist(df['strength'], bins=30)\n"
        "   plt.axvline(df['strength'].mean(),\n"
        "               color='red', linestyle='--')\n"
        "   plt.savefig('plots/strength_distribution.png')"
    ),
    "Chart 2 — Correlation Heatmap",
    (
        "Shows how strongly each ingredient correlates with strength.\n\n"
        "Key findings from the heatmap:\n"
        "    - cement: strongest positive link to strength\n"
        "    - age: second strongest positive link\n"
        "    - water: strongest negative link (more water = weaker)\n"
        "    - superplasticizer: moderate positive influence\n\n"
        "Code:\n"
        "   corr = df.corr()\n"
        "   ax.imshow(corr, cmap='coolwarm', vmin=-1, vmax=1)\n"
        "   # cells labelled with their numeric value"
    ),
    top=2.1, height=5.1, fs=12
)

# ════════════════════════════════════════════════════════════════
# SLIDE 9  —  STEP 3 PREPROCESSING
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "Step 3 — Preprocessing the Data",
       "Preparing the data correctly so the model can learn from it")

# Part A
tx(sl, "Part A — Train / Test Split", 0.5, 1.45, 8.0, 0.4, size=14, bold=True, color=NAVY)
rect(sl, 0.5, 1.9, 0.05, 1.5, BLUE_ACC)
tx(sl, (
    "We divide the 1,030 samples into two groups:\n"
    "    - Training set (80%) — 824 samples the model learns from\n"
    "    - Test set     (20%) — 206 samples we hide and use only to measure accuracy\n\n"
    "Code:   X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)"
),  0.65, 1.9, 11.5, 1.5, size=12, color=DARK_GRAY)

divider(sl, 3.55)

# Part B
tx(sl, "Part B — Feature Scaling with StandardScaler", 0.5, 3.65, 8.0, 0.4, size=14, bold=True, color=NAVY)
rect(sl, 0.5, 4.1, 0.05, 2.0, RED_ACC)
tx(sl, (
    "Problem: cement values (~300 kg/m3) are 50 times larger than superplasticizer values (~6 kg/m3).\n"
    "Without scaling, the model thinks cement matters 50x more — just because the number is bigger. That is wrong.\n\n"
    "StandardScaler transforms every feature to have mean = 0 and standard deviation = 1, making all features comparable.\n\n"
    "Critical rule: fit the scaler ONLY on training data, then apply the same scale to test data.\n"
    "Fitting on test data too would let the model 'peek' at test information — this is called data leakage."
),  0.65, 4.1, 11.5, 2.0, size=12, color=DARK_GRAY)

divider(sl, 6.25)

rect(sl, 0.5, 6.35, 12.33, 1.0, NEAR_WHITE)
tx(sl, (
    "scaler = StandardScaler()\n"
    "X_train = scaler.fit_transform(X_train)   # learn scale from training data, then apply it\n"
    "X_test  = scaler.transform(X_test)        # apply the same scale — do NOT fit again"
),  0.65, 6.42, 12.0, 0.9, size=12, color=CODE_GREEN)
# draw code bg
rect(sl, 0.5, 6.35, 12.33, 1.0, CODE_BG)
tx(sl, (
    "scaler = StandardScaler()\n"
    "X_train = scaler.fit_transform(X_train)   # learn scale from training data, then apply it\n"
    "X_test  = scaler.transform(X_test)        # apply the same scale — do NOT fit again"
),  0.65, 6.42, 12.0, 0.9, size=12, color=CODE_GREEN)

# ════════════════════════════════════════════════════════════════
# SLIDE 10  —  STEP 4 TRAINING
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "Step 4 — Training the Model",
       "Using a Random Forest Regressor from scikit-learn")

two_col(sl,
    "What is a Random Forest?",
    (
        "A Random Forest builds many decision trees — each one looks at a random sample of the data and a random subset of features, then makes its own prediction.\n\n"
        "The final answer is the average of all tree predictions. Because each tree is different, errors tend to cancel out, producing a more stable and accurate result than any single tree.\n\n"
        "Think of it like consulting 200 independent engineers and averaging their answers.\n\n"
        "We chose it over linear regression because concrete strength does not follow a simple linear relationship with its ingredients. Cement, water, and age interact in complex, non-linear ways that a Random Forest handles naturally."
    ),
    "The Code",
    (
        "from sklearn.ensemble import RandomForestRegressor\n\n"
        "model = RandomForestRegressor(\n"
        "    n_estimators = 200,\n"
        "    max_depth    = None,\n"
        "    random_state = 42,\n"
        "    n_jobs       = -1\n"
        ")\n\n"
        "model.fit(X_train, y_train)\n\n"
        "Parameter notes:\n"
        "  n_estimators=200  — number of trees built\n"
        "  max_depth=None    — trees grow until fully detailed\n"
        "  random_state=42   — same result on every run\n"
        "  n_jobs=-1         — use all available CPU cores"
    ),
    top=1.45, height=5.75, fs=12
)

# ════════════════════════════════════════════════════════════════
# SLIDE 11  —  STEP 5 EVALUATION
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "Step 5 — Evaluating the Model",
       "Measuring how well the model predicts on data it has never seen")

# Three metric boxes
metrics = [
    ("R2 Score", "0.8820", NAVY,
     "R-squared measures how well the model explains the variation in concrete strength.\n\n"
     "Scale: 0 (random guessing) to 1.0 (perfect predictions).\n\n"
     "0.882 means our model accounts for 88.2% of the variation — excellent for this type of data."),
    ("Mean Absolute Error", "3.63 MPa", NAVY2,
     "MAE is the average gap between predicted and actual strength across all 206 test samples.\n\n"
     "An average error of 3.63 MPa is small relative to the full range of 2 to 82 MPa.\n\n"
     "Interpretation: on a typical prediction around 37 MPa, we are off by roughly 10%."),
    ("Root Mean Squared Error", "4.55 MPa", BLUE_ACC,
     "RMSE penalises large errors more heavily than MAE. If RMSE is close to MAE, there are no catastrophic outlier predictions.\n\n"
     "Our values (3.63 and 4.55) are close together, confirming the model is consistently accurate — not just good on average."),
]
for i, (name, val, col, desc) in enumerate(metrics):
    x = 0.4 + i * 4.3
    rect(sl, x, 1.45, 4.0, 1.1, col)
    tx(sl, name,  x+0.12, 1.52, 3.75, 0.38, size=12, bold=True, color=WHITE)
    tx(sl, val,   x+0.12, 1.88, 3.75, 0.55, size=22, bold=True, color=WHITE)
    rect(sl, x, 2.57, 4.0, 4.65, NEAR_WHITE)
    tx(sl, desc,  x+0.14, 2.68, 3.72, 4.45, size=12, color=DARK_GRAY)

tx(sl, "Code:   y_pred = model.predict(X_test)   |   r2_score(y_test, y_pred)   |   mean_absolute_error(...)   |   np.sqrt(mean_squared_error(...))",
   0.4, 7.15, 12.5, 0.3, size=10, color=MID_GRAY, italic=True)

# ════════════════════════════════════════════════════════════════
# SLIDE 12  —  STEPS 6 & 7
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "Steps 6 & 7 — Saving the Model and Making Predictions",
       "Storing the trained model and using it for new concrete mix inputs")

two_col(sl,
    "Step 6 — Saving with joblib",
    (
        "After training, we save three files so the model never needs to be retrained:\n\n"
        "    rf_model.joblib      — the trained Random Forest\n"
        "    scaler.joblib        — the fitted StandardScaler\n"
        "    feature_names.joblib — column order list\n\n"
        "Why save the scaler?\n"
        "New input data must be scaled the same way as the training data. Using a fresh scaler on new data gives different scale values and produces wrong predictions.\n\n"
        "Code:\n"
        "   import joblib\n"
        "   joblib.dump(model,  'model/rf_model.joblib')\n"
        "   joblib.dump(scaler, 'model/scaler.joblib')"
    ),
    "Step 7 — predict.py",
    (
        "The user opens predict.py and edits the values at the top:\n\n"
        "   cement           = 300.0\n"
        "   slag             = 50.0\n"
        "   fly_ash          = 100.0\n"
        "   water            = 180.0\n"
        "   superplasticizer = 10.0\n"
        "   coarse_aggregate = 970.0\n"
        "   fine_aggregate   = 780.0\n"
        "   age              = 28\n\n"
        "Then runs:  python predict.py\n\n"
        "Output:\n"
        "   Predicted Strength:  35.63 MPa\n"
        "   Classification:      Normal Strength\n"
        "                        (suitable for general construction)\n\n"
        "No retraining needed. Result in under one second."
    ),
    top=1.45, height=5.75, fs=12
)

# ════════════════════════════════════════════════════════════════
# SLIDE 13  —  RESULTS SUMMARY
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "Results Summary",
       "Final performance on 206 unseen test samples")

rect(sl, 0.5, 1.45, 12.33, 1.3, NAVY)
tx(sl, "R2 = 0.8820          MAE = 3.63 MPa          RMSE = 4.55 MPa",
   0.5, 1.6, 12.33, 0.9, size=26, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

tx(sl, "Interpretation", 0.5, 2.9, 5.9, 0.4, size=14, bold=True, color=NAVY)
rect(sl, 0.5, 3.35, 0.05, 3.9, BLUE_ACC)
tx(sl, (
    "The model correctly accounts for 88.2% of the variation in concrete strength across all test samples.\n\n"
    "On average, predictions are only 3.63 MPa away from the actual measured value.\n\n"
    "The small gap between MAE (3.63) and RMSE (4.55) confirms no catastrophically wrong predictions — accuracy is consistent throughout the test set.\n\n"
    "This level of accuracy is sufficient for real mix-design screening decisions."
),  0.65, 3.35, 5.75, 3.9, size=13, color=DARK_GRAY)

tx(sl, "Charts Generated", 7.0, 2.9, 5.9, 0.4, size=14, bold=True, color=NAVY)
charts = [
    ("strength_distribution.png", "Histogram of all strength values — confirms bell-shaped distribution centred ~37 MPa"),
    ("correlation_heatmap.png",   "9x9 colour-coded heatmap — cement and age correlate most with strength; water correlates negatively"),
    ("actual_vs_predicted.png",   "Scatter plot of test predictions vs actual values — points cluster tightly along the ideal diagonal"),
    ("feature_importance.png",    "Bar chart of Random Forest feature importances — cement, age, and water are the top three contributors"),
]
for i, (name, desc) in enumerate(charts):
    y = 3.35 + i * 0.95
    rect(sl, 7.0, y, 6.0, 0.88, NEAR_WHITE)
    rect(sl, 7.0, y, 0.05, 0.88, RED_ACC)
    tx(sl, name, 7.15, y+0.06, 5.75, 0.3, size=11, bold=True, color=NAVY)
    tx(sl, desc, 7.15, y+0.4,  5.75, 0.44, size=11, color=DARK_GRAY)

# ════════════════════════════════════════════════════════════════
# SLIDE 14  —  GITHUB ACCESS
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "Accessing the Repository",
       "github.com/kobiOGUA/concrete-strength-predictor")

tx(sl, "The complete project — code, data, trained model, plots, and documentation — is available publicly on GitHub.",
   0.5, 1.45, 12.33, 0.42, size=13, color=DARK_GRAY, italic=True)
divider(sl, 1.98)

steps_r = [
    ("Step 1", "Install Git",
     "Download the Git version control tool from  git-scm.com  and run the installer with default settings. This only needs to be done once per computer."),
    ("Step 2", "Open a terminal",
     "On Windows: press Win + R, type cmd, and press Enter. This opens the Command Prompt. Alternatively, use PowerShell or the VS Code integrated terminal."),
    ("Step 3", "Clone the repository",
     "In the terminal, type the following command and press Enter:\n\ngit clone https://github.com/kobiOGUA/concrete-strength-predictor.git\n\nThis downloads the entire project folder to your computer."),
    ("Step 4", "Install libraries and run",
     "Navigate into the folder:   cd concrete-strength-predictor\nInstall requirements:        pip install pandas numpy matplotlib scikit-learn joblib\nTrain the model:             python model.py\nMake a prediction:           edit predict.py values, then run  python predict.py"),
]
for i, (step, title, body) in enumerate(steps_r):
    y = 2.1 + i * 1.28
    row_col = NEAR_WHITE if i % 2 == 0 else WHITE
    rect(sl, 0.5, y, 12.33, 1.22, row_col)
    rect(sl, 0.5, y, 1.3, 1.22, NAVY)
    tx(sl, step, 0.5, y+0.12, 1.3, 0.38, size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    tx(sl, title, 1.95, y+0.1, 10.7, 0.35, size=13, bold=True, color=NAVY)
    tx(sl, body,  1.95, y+0.46, 10.7, 0.72, size=11, color=DARK_GRAY)

rect(sl, 0.5, 7.2, 12.33, 0.25, NAVY)
tx(sl, "No internet connection required after the initial library installation. The model runs entirely offline.",
   0.6, 7.22, 12.1, 0.22, size=11, color=WHITE, align=PP_ALIGN.CENTER)

# ════════════════════════════════════════════════════════════════
# SLIDE 15  —  HOW TO USE PREDICT.PY
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, WHITE)
header(sl, "How to Use the Predictor",
       "Three steps to get a prediction for any concrete mix")

instructions = [
    ("1", "Open predict.py in any text editor",
     "Use Notepad, VS Code, or any editor you prefer. Find the section at the top of the file labelled  EDIT YOUR INPUT VALUES HERE."),
    ("2", "Change the ingredient numbers to match your mix",
     "Each variable has a comment showing its unit and typical range. For example:\n"
     "    cement = 350.0    (kg/m3, range 100-540)\n"
     "    water  = 170.0    (kg/m3, range 120-250)\n"
     "    age    = 28       (days)\n"
     "Change only the numbers on the right side. Do not change the variable names."),
    ("3", "Save the file and run it",
     "In the terminal, navigate to the project folder and type:   python predict.py\n"
     "The result prints immediately:\n"
     "    Predicted Compressive Strength:  35.63 MPa\n"
     "    Classification: Normal Strength (20-40 MPa) — suitable for general construction"),
]
for i, (num, title, body) in enumerate(instructions):
    y = 1.5 + i * 1.9
    rect(sl, 0.5, y, 1.1, 1.75, NAVY)
    tx(sl, num, 0.5, y+0.52, 1.1, 0.72, size=32, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    rect(sl, 1.65, y, 11.2, 1.75, NEAR_WHITE if i%2==0 else WHITE)
    rect(sl, 1.65, y, 0.05, 1.75, RED_ACC if i%2==1 else BLUE_ACC)
    tx(sl, title, 1.82, y+0.1,  10.9, 0.4, size=14, bold=True, color=NAVY)
    tx(sl, body,  1.82, y+0.52, 10.9, 1.15, size=12, color=DARK_GRAY)

rect(sl, 0.5, 7.22, 12.33, 0.25, NAVY)
tx(sl, "No retraining required. Run model.py once, then use predict.py as many times as needed.",
   0.6, 7.24, 12.1, 0.22, size=11, color=WHITE, align=PP_ALIGN.CENTER)

# ════════════════════════════════════════════════════════════════
# SLIDES 16-24  —  CONTRIBUTORS
# ════════════════════════════════════════════════════════════════

contributors = [
    (
        "Nnamdi-Ebilah Emmanuel Chimela",
        "Dataset Acquisition and Exploratory Data Analysis",
        (
            "Emmanuel was responsible for sourcing and understanding the dataset before any code was written.\n\n"
            "He identified the UCI Concrete Compressive Strength dataset — 1,030 real laboratory records compiled by I-Cheng Yeh in 1998 — as the most appropriate dataset for this project.\n\n"
            "He loaded it into Python using pandas and ran an initial inspection: checking the shape (1,030 rows, 9 columns), confirming there were zero missing values, and reviewing the statistical summary to understand the range and distribution of each feature.\n\n"
            "He also designed and produced the strength distribution histogram, which was the first visualisation the team reviewed together."
        ),
        (
            "Used pd.read_csv('concrete_data.csv') to load the dataset into a pandas DataFrame.\n\n"
            "Called df.shape to verify dimensions: (1030, 9).\n\n"
            "Called df.describe() to obtain the full statistical profile — mean, min, max, standard deviation for all nine columns.\n\n"
            "Checked for missing data: df.isnull().sum().sum() returned 0.\n\n"
            "Drew the histogram:\n"
            "   plt.hist(df['strength'], bins=30, color='steelblue')\n\n"
            "Added a mean reference line:\n"
            "   plt.axvline(df['strength'].mean(), color='red', linestyle='--')\n\n"
            "Saved the chart:\n"
            "   plt.savefig('plots/strength_distribution.png')"
        )
    ),
    (
        "Nwachi-Nobert Albert Chisom",
        "Data Preprocessing and Feature Scaling",
        (
            "Albert handled all data preparation steps — the work that sits between raw data and model training.\n\n"
            "He separated the eight input features (X) from the target output (y), then divided the 1,030 samples into a training set of 824 and a test set of 206 using an 80/20 split.\n\n"
            "He then applied StandardScaler to normalise the features. Without scaling, cement values (~300) would appear far more significant than superplasticizer values (~6) simply because they are numerically larger — a problem that has nothing to do with actual importance.\n\n"
            "Albert also enforced the critical rule: the scaler is fitted on training data only, then applied equally to test data. Fitting on test data would constitute data leakage and produce artificially inflated accuracy."
        ),
        (
            "Separated features and target:\n"
            "   X = df[feature_cols].values\n"
            "   y = df['strength'].values\n\n"
            "Split the data:\n"
            "   train_test_split(X, y, test_size=0.20, random_state=42)\n"
            "   Result: 824 training samples, 206 test samples\n\n"
            "random_state=42 ensures the same split is produced on every run, making results reproducible.\n\n"
            "Created the scaler:\n"
            "   scaler = StandardScaler()\n\n"
            "Fitted and transformed training data:\n"
            "   X_train = scaler.fit_transform(X_train)\n\n"
            "Applied the same fitted scaler to test data — no refitting:\n"
            "   X_test = scaler.transform(X_test)"
        )
    ),
    (
        "Obi David Chinecherem",
        "Model Selection and Training",
        (
            "David researched and selected the most suitable algorithm for this regression problem, then wrote and executed the training code.\n\n"
            "He chose RandomForestRegressor over simpler alternatives such as linear regression because concrete strength does not behave linearly. The relationship between cement, water, age and strength involves complex interactions that a single equation cannot capture.\n\n"
            "A Random Forest builds many independent decision trees, each trained on a random sample of the data. Their averaged output is more stable and accurate than any individual tree — a technique known as ensemble learning.\n\n"
            "He configured the hyperparameters deliberately: 200 trees for stability, no depth limit to allow full detail, random_state for reproducibility, and all CPU cores to speed up training."
        ),
        (
            "Imported the model class:\n"
            "   from sklearn.ensemble import RandomForestRegressor\n\n"
            "Configured and instantiated the model:\n"
            "   model = RandomForestRegressor(\n"
            "       n_estimators = 200,   # number of trees\n"
            "       max_depth    = None,  # grow until fully detailed\n"
            "       random_state = 42,    # reproducible results\n"
            "       n_jobs       = -1     # use all CPU cores\n"
            "   )\n\n"
            "Trained the model on the scaled training data:\n"
            "   model.fit(X_train, y_train)\n\n"
            "Documented the rationale for model choice: non-linear data, no need to specify relationships manually, robust to outliers, interpretable via feature importances."
        )
    ),
    (
        "Odewunmi Ayanfeoluwa",
        "Model Evaluation and Performance Metrics",
        (
            "Ayanfeoluwa was responsible for measuring how accurately the trained model performs on data it has never seen before.\n\n"
            "She generated predictions on the 206 test samples, then computed three standard regression metrics: R-squared (overall explanatory power), MAE (average error magnitude), and RMSE (error with heavier penalty for large mistakes).\n\n"
            "Results: R2 = 0.8820, MAE = 3.63 MPa, RMSE = 4.55 MPa.\n\n"
            "She also produced the Actual vs Predicted scatter plot, which allows a visual assessment of model quality: points close to the red diagonal line represent accurate predictions, while points far from it represent errors."
        ),
        (
            "Generated predictions on test set:\n"
            "   y_pred = model.predict(X_test)\n\n"
            "Computed all three metrics:\n"
            "   r2   = r2_score(y_test, y_pred)              # 0.8820\n"
            "   mae  = mean_absolute_error(y_test, y_pred)   # 3.63 MPa\n"
            "   rmse = np.sqrt(mean_squared_error(...))      # 4.55 MPa\n\n"
            "Built the scatter plot:\n"
            "   ax.scatter(y_test, y_pred, alpha=0.6)\n\n"
            "Added the perfect-prediction reference line:\n"
            "   ax.plot([min_v, max_v], [min_v, max_v], 'r--')\n\n"
            "Annotated chart title with all three metric values.\n\n"
            "Saved to:  plots/actual_vs_predicted.png"
        )
    ),
    (
        "Ogbolu Chietomgi Ifeoma Esther",
        "Model Serialization — Saving and Loading",
        (
            "Ifeoma handled making the trained model persistent — saving it to disk so users can make predictions at any time without repeating the training step.\n\n"
            "She saved three separate files: the trained model itself, the fitted scaler, and the list of feature column names. All three are necessary for predict.py to work correctly.\n\n"
            "She also wrote the loading code in predict.py and added error handling: if the model files do not yet exist, the script prints a clear, human-readable message telling the user to run model.py first rather than producing a confusing Python traceback.\n\n"
            "This contribution is what makes the project usable as a standalone prediction tool rather than just a training script."
        ),
        (
            "Saved the trained model:\n"
            "   joblib.dump(model, 'model/rf_model.joblib')\n\n"
            "Saved the fitted scaler:\n"
            "   joblib.dump(scaler, 'model/scaler.joblib')\n\n"
            "Saved the feature name list:\n"
            "   joblib.dump(feature_cols, 'model/feature_names.joblib')\n\n"
            "Wrote the loading code in predict.py:\n"
            "   model  = joblib.load('model/rf_model.joblib')\n"
            "   scaler = joblib.load('model/scaler.joblib')\n\n"
            "Added file-not-found error handling:\n"
            "   try:\n"
            "       model = joblib.load(...)\n"
            "   except FileNotFoundError:\n"
            "       print('Please run model.py first.')\n"
            "       raise SystemExit(1)"
        )
    ),
    (
        "Oguadinma Kobichukwura",
        "Correlation Heatmap Visualisation",
        (
            "Kobichukwura built the correlation heatmap entirely using matplotlib and numpy — without any additional charting libraries such as seaborn.\n\n"
            "The heatmap visualises the pairwise correlation between all nine columns in the dataset. Cells closer to +1.0 (dark red) indicate a strong positive relationship; cells closer to -1.0 (dark blue) indicate a strong negative relationship.\n\n"
            "Key findings the heatmap revealed:\n"
            "   cement: strongest positive correlation with strength\n"
            "   age: second strongest positive correlation\n"
            "   water: strongest negative correlation — more water consistently weakens concrete\n"
            "   superplasticizer: moderate positive influence\n\n"
            "These insights directly informed the team's understanding of the data before training."
        ),
        (
            "Computed the correlation matrix:\n"
            "   corr = df[all_cols].corr().round(2)\n\n"
            "Rendered as a colour image using matplotlib:\n"
            "   im = ax.imshow(corr.values,\n"
            "                  cmap='coolwarm',\n"
            "                  vmin=-1, vmax=1)\n\n"
            "Added a colour bar legend:\n"
            "   plt.colorbar(im, ax=ax)\n\n"
            "Labelled both axes with feature names (rotated 45 degrees for readability).\n\n"
            "Annotated every cell with its numeric value using nested loops:\n"
            "   for i in range(n):\n"
            "     for j in range(n):\n"
            "       ax.text(j, i, f'{mat[i,j]:.2f}', ...)\n\n"
            "Saved to:  plots/correlation_heatmap.png"
        )
    ),
    (
        "Ogunade Ibukunoluwa Solomon",
        "Feature Importance Visualisation",
        (
            "Solomon extracted the feature importance scores from the trained Random Forest and produced the feature importance bar chart.\n\n"
            "After training, scikit-learn automatically calculates how much each feature contributed to the model's decisions across all 200 trees. This is stored in model.feature_importances_ as a numpy array of values that sum to 1.0.\n\n"
            "Solomon sorted the features from most to least important and visualised them as a ranked bar chart. This provides an immediately clear answer to the question: which ingredients matter most?\n\n"
            "Result: cement, age, and water are the three most influential features — consistent with domain knowledge about concrete behaviour."
        ),
        (
            "Extracted importance scores from the trained model:\n"
            "   importances = model.feature_importances_\n\n"
            "Sorted features in descending order of importance:\n"
            "   indices = np.argsort(importances)[::-1]\n"
            "   sorted_names = [feature_cols[i] for i in indices]\n"
            "   sorted_imps  = importances[indices]\n\n"
            "Drew the bar chart:\n"
            "   bars = ax.bar(range(len(sorted_names)),\n"
            "                 sorted_imps, color='steelblue')\n\n"
            "Added numeric annotations above each bar:\n"
            "   for bar, val in zip(bars, sorted_imps):\n"
            "       ax.text(bar.get_x() + bar.get_width()/2,\n"
            "               bar.get_height() + 0.002,\n"
            "               f'{val:.3f}', ha='center')\n\n"
            "Styled axes, applied rotated labels, called tight_layout().\n\n"
            "Saved to:  plots/feature_importance.png"
        )
    ),
    (
        "Ojo Inioluwa Joel",
        "Prediction Script — predict.py",
        (
            "Joel designed and wrote the entire predict.py script — the primary interface that end users interact with.\n\n"
            "His design principle was simplicity: a user should not need to understand machine learning to use the tool. They should only need to change a few numbers, run the script, and read the result.\n\n"
            "He structured the file with a clearly labelled user-editable section at the top, separated from the model logic below by a comment boundary. This prevents accidental edits to the prediction logic.\n\n"
            "He also added a strength classification system (Low / Normal / High / Very High) so users receive a meaningful interpretation alongside the raw MPa value, and formatted the output table for clean terminal readability."
        ),
        (
            "Structured user input at the top of the file with inline comments showing units and typical ranges.\n\n"
            "Built the input array for the model:\n"
            "   input_values = np.array([[\n"
            "       cement, slag, fly_ash, water,\n"
            "       superplasticizer, coarse_aggregate,\n"
            "       fine_aggregate, age\n"
            "   ]])\n\n"
            "Applied the saved scaler to new input:\n"
            "   input_scaled = scaler.transform(input_values)\n\n"
            "Generated the prediction:\n"
            "   result = model.predict(input_scaled)[0]\n\n"
            "Added classification logic:\n"
            "   if result < 20:   grade = 'Low Strength'\n"
            "   elif result < 40: grade = 'Normal Strength'\n"
            "   elif result < 60: grade = 'High Strength'\n"
            "   else:             grade = 'Very High Strength'"
        )
    ),
    (
        "Okafor Chikamso Praise",
        "Documentation and Project Structure",
        (
            "Chikamso organised the full project directory structure and authored all project documentation.\n\n"
            "She created the model/ and plots/ output folders inside model.py using os.makedirs() with exist_ok=True, so the script works on first run without manual setup.\n\n"
            "She also ensured all file paths in both scripts use os.path.abspath(__file__) rather than relative paths. This means the code works correctly regardless of which directory the user runs it from — a common source of errors in beginner projects.\n\n"
            "She wrote the USER_GUIDE.md for end users and the PROJECT_BREAKDOWN.md for technical reviewers, covering each pipeline step with code snippets, explanation, and individual credit for all nine contributors."
        ),
        (
            "Created output directories at the start of model.py:\n"
            "   os.makedirs('model/', exist_ok=True)\n"
            "   os.makedirs('plots/', exist_ok=True)\n\n"
            "Implemented portable file paths using:\n"
            "   BASE_DIR  = os.path.dirname(os.path.abspath(__file__))\n"
            "   DATA_PATH = os.path.join(BASE_DIR, 'concrete_data.csv')\n\n"
            "Wrote USER_GUIDE.md covering:\n"
            "   - Library installation\n"
            "   - Running model.py\n"
            "   - Using predict.py\n"
            "   - Input ranges and units\n"
            "   - Strength classification table\n"
            "   - Chart interpretation guide\n"
            "   - Frequently asked questions\n\n"
            "Wrote PROJECT_BREAKDOWN.md covering:\n"
            "   - Full step-by-step pipeline with code\n"
            "   - Individual credit for all 9 contributors\n"
            "   - Key concepts reference table"
        )
    ),
]

for idx, (name, role, what, how) in enumerate(contributors):
    sl = prs.slides.add_slide(BLANK)
    contributor(sl, name, role, what, how, idx+1, 9)

# ════════════════════════════════════════════════════════════════
# SLIDE 25  —  CONCLUSION
# ════════════════════════════════════════════════════════════════
sl = prs.slides.add_slide(BLANK)
rect(sl, 0, 0, 13.33, 7.5, NAVY)
rect(sl, 0, 0, 0.3, 7.5, RED_ACC)

tx(sl, "MACHINE LEARNING  —  GROUP 5",
   1.0, 0.9, 11.3, 0.45, size=12, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)
tx(sl, "Project Summary",
   1.0, 1.4, 11.3, 1.1, size=38, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
rect(sl, 1.0, 2.6, 11.3, 0.03, RGBColor(0x55,0x55,0x77))

summary = [
    ("Dataset",          "1,030 real concrete mix samples from the UCI Machine Learning Repository"),
    ("Model",            "Random Forest Regressor — 200 trees — R2 = 0.882,  MAE = 3.63 MPa,  RMSE = 4.55 MPa"),
    ("Charts",           "Four visualisations: strength distribution, correlation heatmap, actual vs predicted, feature importance"),
    ("Prediction tool",  "predict.py — edit ingredient values, run the script, receive predicted strength and classification"),
    ("Documentation",    "USER_GUIDE.md and PROJECT_BREAKDOWN.md included in the repository"),
    ("Repository",       "github.com/kobiOGUA/concrete-strength-predictor — public, free to clone and use"),
]
for i, (label, val) in enumerate(summary):
    row, col = divmod(i, 2)
    x = 1.0 + col * 5.85
    y = 2.8 + row * 1.3
    rect(sl, x, y, 5.6, 1.18, RGBColor(0x24, 0x35, 0x65))
    rect(sl, x, y, 0.05, 1.18, RED_ACC if col else RGBColor(0x9B,0xC4,0xE8))
    tx(sl, label, x+0.18, y+0.1,  5.3, 0.38, size=11, bold=True, color=LIGHT_GRAY)
    tx(sl, val,   x+0.18, y+0.52, 5.3, 0.6,  size=12, color=WHITE)

tx(sl, "Built with Python  |  pandas  |  NumPy  |  Matplotlib  |  scikit-learn",
   1.0, 7.1, 11.3, 0.35, size=12, color=MID_GRAY, align=PP_ALIGN.CENTER, italic=True)

# ── Save ────────────────────────────────────────────────────────
prs.save(OUT)
print(f"Saved  →  {OUT}")
print(f"Slides :  {len(prs.slides)}")
