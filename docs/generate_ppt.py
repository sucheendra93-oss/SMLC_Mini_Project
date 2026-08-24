"""
Generates the project presentation as an editable .pptx file.

Run with: python3 docs/generate_ppt.py
Output: Fetal_Health_Classification_PPT.pptx (project root)

Edit slide TEXT/DATA below and re-run any time — it's regenerated from scratch,
so hand edits made directly in PowerPoint will be overwritten by a re-run.
"""

import json
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "docs"
SCREENSHOTS = DOCS_DIR / "screenshots"
STATIC = BASE_DIR / "backend" / "static"
METADATA = json.load(open(BASE_DIR / "backend" / "artifacts" / "metadata.json"))

ACCENT = RGBColor(0x25, 0x63, 0xEB)
DARK = RGBColor(0x0F, 0x17, 0x2A)
GRAY = RGBColor(0x47, 0x55, 0x69)
GREEN = RGBColor(0x15, 0x80, 0x3D)
AMBER = RGBColor(0xB4, 0x50, 0x09)
RED = RGBColor(0xB9, 0x1C, 0x1C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def add_slide():
    return prs.slides.add_slide(BLANK)


def add_background(slide, color=WHITE):
    bg = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.line.fill.background()
    bg.shadow.inherit = False
    slide.shapes._spTree.remove(bg._element)
    slide.shapes._spTree.insert(2, bg._element)
    return bg


def add_text(slide, left, top, width, height, text, size=18, bold=False,
             color=DARK, align=PP_ALIGN.LEFT, font="Calibri"):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        for run in p.runs:
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = color
            run.font.name = font
    return box


def add_bullets(slide, left, top, width, height, items, size=18, color=DARK, bold_first=False):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.space_after = Pt(10)
        for run in p.runs:
            run.font.size = Pt(size)
            run.font.color.rgb = color
    return box


def add_header(slide, title, subtitle=None):
    bar = slide.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(1.15))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()
    bar.shadow.inherit = False
    add_text(slide, 0.5, 0.18, 12, 0.7, title, size=28, bold=True, color=WHITE)
    if subtitle:
        add_text(slide, 0.5, 1.3, 12, 0.5, subtitle, size=14, color=GRAY)


def add_footer(slide, page_num):
    add_text(slide, 0.5, 7.1, 8, 0.3, "Fetal Health Classification — UX25CS635A Mini Project",
              size=10, color=GRAY)
    add_text(slide, 12.3, 7.1, 0.6, 0.3, str(page_num), size=10, color=GRAY, align=PP_ALIGN.RIGHT)


def add_picture_fit(slide, path, left, top, max_w, max_h):
    from PIL import Image
    with Image.open(path) as im:
        w, h = im.size
    ratio = min(max_w / (w / 96), max_h / (h / 96))
    pic_w = (w / 96) * ratio
    pic_h = (h / 96) * ratio
    pic_left = left + (max_w - pic_w) / 2
    pic_top = top + (max_h - pic_h) / 2
    slide.shapes.add_picture(str(path), Inches(pic_left), Inches(pic_top),
                              Inches(pic_w), Inches(pic_h))


# ---------- Slide 1: Title ----------
s = add_slide()
add_background(s, DARK)
add_text(s, 1, 2.3, 11.3, 1.2, "Fetal Health Classification", size=44, bold=True, color=WHITE)
add_text(s, 1, 3.4, 11.3, 0.7,
         "Predicting Fetal Wellbeing from Cardiotocogram (CTG) Data using Supervised Machine Learning",
         size=18, color=RGBColor(0xCB, 0xD5, 0xE1))
add_text(s, 1, 5.6, 11.3, 0.4, "UX25CS635A — Supervised Machine Learning (Classification) Mini Project",
         size=14, color=RGBColor(0x93, 0xC5, 0xFD))
add_text(s, 1, 6.0, 11.3, 0.4, "[Your Name]  |  [USN]  |  29 Aug 2026", size=14, color=RGBColor(0x93, 0xC5, 0xFD))

# ---------- Slide 2: Agenda ----------
s = add_slide()
add_header(s, "Agenda")
add_bullets(s, 0.7, 1.6, 11.5, 5, [
    "Problem Statement & Motivation",
    "Dataset Overview",
    "Methodology",
    "Model Comparison & Results",
    "System Architecture",
    "Live Demo (UI Walkthrough)",
    "Novelty / Innovation",
    "Conclusion & Future Work",
], size=20)
add_footer(s, 2)

# ---------- Slide 3: Problem Statement ----------
s = add_slide()
add_header(s, "Problem Statement & Motivation")
add_bullets(s, 0.7, 1.6, 11.9, 5, [
    "CTG (Cardiotocography) monitors fetal heart rate & uterine contractions during pregnancy.",
    "Manual interpretation by clinicians is time-consuming and can vary between readers.",
    "Missed or delayed detection of an abnormal trace contributes to preventable child/maternal mortality.",
    "Goal: automatically classify a CTG exam as Normal, Suspect, or Pathological from 21 signal-derived features.",
    "This is a multi-class supervised classification problem on tabular data (no NLP / image data involved).",
], size=19)
add_footer(s, 3)

# ---------- Slide 4: Dataset ----------
s = add_slide()
add_header(s, "Dataset Overview")
add_bullets(s, 0.6, 1.5, 5.8, 4.5, [
    "2,126 CTG exam records",
    "21 numeric features: FHR baseline, short/long-term\nvariability, accelerations, decelerations,\nhistogram statistics",
    "Target: fetal_health (3 classes)",
    "Class distribution is imbalanced:",
    "   Normal: 1,655 (77.8%)",
    "   Suspect: 295 (13.9%)",
    "   Pathological: 176 (8.3%)",
], size=17)
add_picture_fit(s, SCREENSHOTS / "class_distribution.png", 6.7, 1.5, 5.9, 5.0)
add_footer(s, 4)

# ---------- Slide 5: Methodology ----------
s = add_slide()
add_header(s, "Methodology")
add_bullets(s, 0.7, 1.5, 11.9, 5.3, [
    "1. Stratified 80/20 train-test split (preserves class ratios)",
    "2. StandardScaler applied inside an sklearn Pipeline (fit on train fold only — no data leakage)",
    "3. 4 candidate models compared with 5-fold stratified cross-validation, scored by macro-F1:\n"
    "     Logistic Regression, Decision Tree, Random Forest, SVM (RBF)",
    "4. class_weight=\"balanced\" used on every model to counter the class imbalance",
    "5. Best model re-fit on full training set, evaluated once on the untouched test set",
    "6. Per-prediction explanation: feature_importance × |z-score| highlights which inputs drove that result",
], size=18)
add_footer(s, 5)

# ---------- Slide 6: Model Comparison ----------
s = add_slide()
add_header(s, "Model Comparison (5-fold Cross-Validation)")
add_picture_fit(s, STATIC / "model_comparison.png", 0.8, 1.4, 6.2, 5.4)
cv = METADATA["cv_results"]
rows = [f"{name}: {vals['mean_f1_macro']:.3f} macro-F1" for name, vals in cv.items()]
add_bullets(s, 7.3, 1.8, 5.3, 4, rows, size=19)
add_text(s, 7.3, 5.4, 5.3, 1,
         f"Selected model: {METADATA['best_model']}\n(highest cross-validated macro-F1)",
         size=18, bold=True, color=ACCENT)
add_footer(s, 6)

# ---------- Slide 7: Final Performance ----------
s = add_slide()
add_header(s, "Final Model Performance (Held-out Test Set)")
add_picture_fit(s, STATIC / "confusion_matrix.png", 0.8, 1.4, 5.6, 5.0)
tm = METADATA["test_metrics"]
rep = tm["classification_report"]
lines = [f"Test Accuracy: {tm['accuracy']*100:.1f}%", f"Macro F1: {tm['f1_macro']*100:.1f}%", ""]
for cls in ["Normal", "Suspect", "Pathological"]:
    m = rep[cls]
    lines.append(f"{cls}: P={m['precision']:.2f}  R={m['recall']:.2f}  F1={m['f1-score']:.2f}")
add_bullets(s, 6.8, 1.6, 5.8, 4.5, lines, size=19)
add_footer(s, 7)

# ---------- Slide 8: Architecture ----------
s = add_slide()
add_header(s, "System Architecture")
box = s.shapes.add_shape(1, Inches(0.9), Inches(2.2), Inches(4.5), Inches(1.3))
box.fill.solid(); box.fill.fore_color.rgb = RGBColor(0xDB, 0xEA, 0xFE); box.line.color.rgb = ACCENT
tf = box.text_frame; tf.word_wrap = True
tf.paragraphs[0].text = "React Frontend\n(Vite build)"
tf.paragraphs[0].alignment = PP_ALIGN.CENTER
for run in tf.paragraphs[0].runs:
    run.font.size = Pt(18); run.font.bold = True; run.font.color.rgb = DARK

box2 = s.shapes.add_shape(1, Inches(7.9), Inches(2.2), Inches(4.6), Inches(1.3))
box2.fill.solid(); box2.fill.fore_color.rgb = RGBColor(0xDB, 0xEA, 0xFE); box2.line.color.rgb = ACCENT
tf2 = box2.text_frame; tf2.word_wrap = True
tf2.paragraphs[0].text = "FastAPI Backend\n/api/predict, /api/model-info"
tf2.paragraphs[0].alignment = PP_ALIGN.CENTER
for run in tf2.paragraphs[0].runs:
    run.font.size = Pt(18); run.font.bold = True; run.font.color.rgb = DARK

arrow = s.shapes.add_connector(1, Inches(5.4), Inches(2.85), Inches(7.9), Inches(2.85))
arrow.line.color.rgb = ACCENT
arrow.line.width = Pt(2.5)
add_text(s, 5.0, 2.35, 3.3, 0.4, "HTTP (JSON)", size=13, color=GRAY, align=PP_ALIGN.CENTER)

box3 = s.shapes.add_shape(1, Inches(7.9), Inches(4.4), Inches(4.6), Inches(1.1))
box3.fill.solid(); box3.fill.fore_color.rgb = RGBColor(0xF1, 0xF5, 0xF9); box3.line.color.rgb = GRAY
tf3 = box3.text_frame; tf3.word_wrap = True
tf3.paragraphs[0].text = "model.joblib + metadata.json\n(produced by train.py)"
tf3.paragraphs[0].alignment = PP_ALIGN.CENTER
for run in tf3.paragraphs[0].runs:
    run.font.size = Pt(14); run.font.color.rgb = DARK

arrow2 = s.shapes.add_connector(1, Inches(10.2), Inches(3.5), Inches(10.2), Inches(4.4))
arrow2.line.color.rgb = GRAY
arrow2.line.width = Pt(2)

add_text(s, 0.9, 5.9, 11.5, 0.6,
         "Single process (uvicorn) serves both the compiled React app and the prediction API — nothing else to deploy for the demo.",
         size=14, color=GRAY, align=PP_ALIGN.CENTER)
add_footer(s, 8)

# ---------- Slide 9-11: UI Screenshots ----------
ui_slides = [
    ("Live Demo — Predict Form", "predict_form.jpg",
     "21 CTG features grouped by category, with one-click sample cases\nfor Normal / Suspect / Pathological to speed up testing."),
    ("Live Demo — Prediction Result", "predict_result.jpg",
     "Predicted class, per-class probability bars, and the top contributing\nfeatures behind this specific prediction."),
    ("Live Demo — Model Performance Tab", "model_performance.jpg",
     "Accuracy, per-class precision/recall/F1, the model comparison chart,\nand the confusion matrix — all served live from the trained model."),
]
for i, (title, img, caption) in enumerate(ui_slides):
    s = add_slide()
    add_header(s, title)
    add_picture_fit(s, SCREENSHOTS / img, 1.0, 1.4, 11.3, 4.9)
    add_text(s, 1.0, 6.4, 11.3, 0.6, caption, size=14, color=GRAY, align=PP_ALIGN.CENTER)
    add_footer(s, 9 + i)

# ---------- Slide 12: Novelty ----------
s = add_slide()
add_header(s, "Novelty / Innovation")
add_bullets(s, 0.7, 1.6, 11.9, 5, [
    "Automatic model selection across 4 algorithms via cross-validated macro-F1 (not one hardcoded model)",
    "Explicit class-imbalance handling (class_weight=\"balanced\"), surfaced in the UI rather than hidden",
    "Per-prediction explainability: importance × deviation-from-normal ranking, not just a bare label",
    "One-click realistic sample cases (drawn from the real dataset) for fast, reliable demoing",
    "Single-process deployment: one FastAPI server serves both the API and the built React UI",
], size=19)
add_footer(s, 12)

# ---------- Slide 13: Conclusion & Future Work ----------
s = add_slide()
add_header(s, "Conclusion & Future Work")
add_text(s, 0.7, 1.5, 11.5, 0.4, "Conclusion", size=18, bold=True, color=ACCENT)
add_bullets(s, 0.7, 1.9, 11.9, 1.8, [
    f"Random Forest achieved {tm['accuracy']*100:.1f}% test accuracy and {tm['f1_macro']*100:.1f}% macro-F1 "
    "on unseen CTG data, with a working end-to-end web app for real-time predictions.",
], size=18)
add_text(s, 0.7, 3.9, 11.5, 0.4, "Future Work", size=18, bold=True, color=ACCENT)
add_bullets(s, 0.7, 4.3, 11.9, 2.5, [
    "Improve recall on the 'Suspect' class (currently 0.66) via SMOTE or threshold tuning",
    "Replace the heuristic explanation with SHAP for rigorous per-prediction attribution",
    "Add a case-history log / authentication for real clinical-workflow use",
], size=18)
add_footer(s, 13)

# ---------- Slide 14: Thank You ----------
s = add_slide()
add_background(s, DARK)
add_text(s, 1, 3.1, 11.3, 1, "Thank You", size=40, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(s, 1, 4.0, 11.3, 0.6, "Questions?", size=20, color=RGBColor(0xCB, 0xD5, 0xE1), align=PP_ALIGN.CENTER)

OUT_PATH = BASE_DIR / "Fetal_Health_Classification_PPT.pptx"
prs.save(OUT_PATH)
print(f"Saved presentation to {OUT_PATH}")
