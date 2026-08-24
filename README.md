# Fetal Health Classification

**Course:** UX25CS635A — Supervised Machine Learning (Classification), Mini Project
**Type:** Individual project
**Deadline:** 29 Aug 2026

A web app that predicts fetal wellbeing — **Normal**, **Suspect**, or **Pathological**
— from Cardiotocogram (CTG) exam readings, using a machine learning model trained
and compared across several classification algorithms.

---

## 1. Problem Statement

Cardiotocography (CTG) is a routine, non-invasive test that monitors a fetus's
heart rate and the mother's uterine contractions during pregnancy. Obstetricians
read the CTG trace to judge fetal health, but interpretation is manual, can vary
between clinicians, and delayed or missed detection of an abnormal trace can
contribute to preventable child/maternal mortality.

**Goal:** given the 21 numeric features an automated CTG machine already extracts
from the trace (heart rate baseline, variability, accelerations, decelerations,
histogram statistics), train a classifier that flags the case as Normal, Suspect,
or Pathological — giving clinicians a fast, consistent second opinion.

This is a **multi-class supervised classification** problem (not regression, not
NLP) — three mutually exclusive output classes from tabular numeric input.

## 2. Dataset

- **Source:** [Fetal Health Classification](https://www.kaggle.com/andrewmvd/fetal-health-classification) (Kaggle, originally from a CTG study), stored locally at `data/fetal_health.csv`.
- **Size:** 2,126 CTG exam records.
- **Features:** 21 numeric columns per record — FHR baseline, short/long-term
  variability, accelerations/decelerations rates, and 10 histogram-derived
  statistics of the FHR signal.
- **Target:** `fetal_health` ∈ {1 = Normal, 2 = Suspect, 3 = Pathological}.
- **Class balance (important):** the dataset is naturally imbalanced —

  | Class | Count | % |
  |---|---|---|
  | Normal | 1,655 | 77.8% |
  | Suspect | 295 | 13.9% |
  | Pathological | 176 | 8.3% |

  A model that just predicts "Normal" every time would score ~78% accuracy while
  being clinically useless — this is why **macro-F1** (treats all 3 classes
  equally) is used as the model-selection metric, not raw accuracy, and why every
  candidate model is trained with `class_weight="balanced"`.

## 3. Methodology

1. **Train/test split** — 80/20, stratified by class, so the test set keeps the
   same class proportions.
2. **Preprocessing** — `StandardScaler` (zero mean, unit variance) inside an
   sklearn `Pipeline`, fit only on the training fold each time (no data leakage).
3. **Model selection** — 4 candidate classifiers are compared with **5-fold
   stratified cross-validation** on the training set, scored by macro-F1:
   - Logistic Regression
   - Decision Tree
   - Random Forest
   - SVM (RBF kernel)

   All four use `class_weight="balanced"` to counter the class imbalance.
4. **Final evaluation** — the best cross-validated model is re-fit on the full
   training set and scored once on the held-out test set (accuracy, macro-F1,
   per-class precision/recall/F1, confusion matrix).
5. **Explainability (per-prediction)** — for each prediction, the API also
   returns the top 5 features that most likely drove that particular
   classification, ranked by `feature_importance × |z-score of the input value|`
   — i.e., features that are both important to the model *and* unusually far
   from the population average for this patient.

### Result

| Model | CV macro-F1 |
|---|---|
| Logistic Regression | 0.771 |
| Decision Tree | 0.878 |
| **Random Forest (selected)** | **0.894** |
| SVM (RBF) | 0.825 |

**Test set performance (Random Forest, 426 held-out samples):**

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Normal | 0.94 | 0.98 | 0.96 | 332 |
| Suspect | 0.89 | 0.66 | 0.76 | 59 |
| Pathological | 0.91 | 0.91 | 0.91 | 35 |
| **Overall accuracy** | | | **93.4%** | 426 |
| **Macro F1** | | | **0.878** | |

Recall on "Suspect" (0.66) is the weakest point — the model tends to instead
call some Suspect cases Normal or Pathological. This is flagged in the app and
is the main avenue noted for future improvement (see §8).

## 4. System Architecture

![System Architecture](docs/screenshots/architecture.png)

Everything runs from **one process** (`uvicorn app:app`) — the same server that
answers `/api/predict` also serves the compiled React app, so there's nothing
extra to deploy or configure for the demo.

## 5. Project Structure

```text
📦 project-root
├── 📂 data
│   └── 📄 fetal_health.csv         # Raw dataset
├── 📂 backend
│   ├── 📄 app.py                   # FastAPI app (API + serves frontend)
│   ├── 📄 train.py                 # Trains + compares models, saves artifacts & charts
│   ├── 📄 requirements.txt         # Python dependencies
│   ├── 📂 artifacts                # Generated model artifacts
│   │   ├── 📄 metadata.json        # Feature list, class names, all metrics, importances
│   │   └── 📄 model.joblib         # Trained sklearn Pipeline (scaler + best classifier)
│   └── 📂 static                   # Static assets for the API
│       ├── 📄 confusion_matrix.png
│       └── 📄 model_comparison.png
├── 📂 frontend
│   ├── 📄 vite.config.js           # Dev-mode proxy to backend on :8000
│   ├── 📂 src
│   │   ├── 📄 App.jsx              # Tab navigation (Predict / Model Performance)
│   │   ├── 📄 features.js          # Field groupings, labels, and 3 preset sample cases
│   │   ├── 📄 ModelPerformance.jsx # Metrics table + charts, fetched from /api/model-info
│   │   ├── 📄 PredictForm.jsx      # 21-feature input form + sample-case quick fill
│   │   └── 📄 ResultCard.jsx       # Prediction, probability bars, contributing factors
│   └── 📂 dist                     # Production build (generated by `npm run build`)
└── 📂 docs
    └── 📂 screenshots              # UI screenshots used in this README / the PPT
```

## 6. Running It

```bash
# 1. Train the model (re-run any time train.py or the data changes)
cd backend
pip install -r requirements.txt
python3 train.py

# 2. Build the frontend
cd ../frontend
npm install
npm run build

# 3. Run the app (single process, serves UI + API)
cd ../backend
python3 -m uvicorn app:app --reload
```

Open **http://127.0.0.1:8000**.

For frontend hot-reload during development, run the backend as above, then in a
second terminal `cd frontend && npm run dev` and open the printed Vite URL
(`/api` and `/charts` are proxied to the backend — see `vite.config.js`).

## 7. Using / Testing the App

- **Predict tab** — fill in the 21 CTG values, or click one of the **Normal /
  Suspect / Pathological** buttons to instantly load a real example of that
  class from the dataset, then click **Predict Fetal Health**. The result panel
  shows the predicted class, a probability bar per class, and the top
  contributing factors for that specific prediction.
- **Model Performance tab** — shows the selected model, test accuracy/F1, class
  distribution, the full per-class precision/recall/F1 table, the 5-fold
  cross-validation comparison chart, and the confusion matrix.
- **API docs** — FastAPI auto-generates an interactive test page at
  `http://127.0.0.1:8000/docs`, useful for demoing the backend directly.

See the "Test cases" table in `docs/` (or the presentation) for a ready-made
validation checklist: 3 known-class predictions + 1 invalid-input case + the
held-out test-set metrics above.

## 8. Novelty / Innovation

- **Automatic model selection**, not a single hardcoded algorithm — 4 models are
  cross-validated and the best is chosen and reported, with the comparison chart
  shown in the UI.
- **Class-imbalance handling** made explicit (`class_weight="balanced"`) and
  called out in the UI rather than silently reporting a misleadingly high
  accuracy on the majority class.
- **Per-prediction explainability** — the app doesn't just output a label, it
  tells the user *why* (which of their input values were both unusual and
  influential for the model), which is closer to how a clinician would want to
  sanity-check an ML flag.
- **One-click realistic sample cases** for fast, reliable demoing/testing
  without hand-typing 21 numbers.

## 9. Future Work

- Improve recall on the "Suspect" class (currently 0.66) — e.g. via SMOTE
  oversampling, threshold tuning, or a cost-sensitive loss.
- Add SHAP-based explanations in place of the current lightweight
  importance × deviation heuristic, for a more rigorous per-prediction
  explanation.
- Add authentication / a case-history log if this were to move beyond a demo.

## 10. References

- Dataset: Ayres-de-Campos et al., *SisPorto 2.0: a program for automated
  analysis of cardiotocograms*, via the Kaggle mirror
  "Fetal Health Classification" by andrewmvd.
- scikit-learn, FastAPI, React (Vite) documentation.
