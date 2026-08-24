"""
Train and compare classifiers for Fetal Health Classification.

Run with: python3 train.py
Produces (in backend/artifacts/):
  - model.joblib        (best trained pipeline: scaler + classifier)
  - metadata.json       (feature names, class names, metrics, feature importances,
                          feature stats used for the explanation heuristic)
  - confusion_matrix.png
  - model_comparison.png
"""

import json
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR.parent / "data" / "fetal_health.csv"
ARTIFACTS_DIR = BASE_DIR / "artifacts"
STATIC_DIR = BASE_DIR / "static"
ARTIFACTS_DIR.mkdir(exist_ok=True)
STATIC_DIR.mkdir(exist_ok=True)

CLASS_NAMES = {1: "Normal", 2: "Suspect", 3: "Pathological"}

df = pd.read_csv(DATA_PATH)
print(f"Loaded {len(df)} rows, {df.shape[1] - 1} features")
print("Class distribution:\n", df["fetal_health"].value_counts().sort_index())

feature_names = [c for c in df.columns if c != "fetal_health"]
X = df[feature_names].values
y = df["fetal_health"].astype(int).values

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

candidates = {
    "Logistic Regression": LogisticRegression(
        max_iter=2000, class_weight="balanced", random_state=42
    ),
    "Decision Tree": DecisionTreeClassifier(
        class_weight="balanced", max_depth=8, random_state=42
    ),
    "Random Forest": RandomForestClassifier(
        n_estimators=300, class_weight="balanced", random_state=42
    ),
    "SVM (RBF)": SVC(
        kernel="rbf", class_weight="balanced", probability=True, random_state=42
    ),
}

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
cv_results = {}
for name, clf in candidates.items():
    pipe = Pipeline([("scaler", StandardScaler()), ("clf", clf)])
    scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="f1_macro")
    cv_results[name] = {"mean_f1_macro": float(scores.mean()), "std_f1_macro": float(scores.std())}
    print(f"{name}: f1_macro = {scores.mean():.4f} (+/- {scores.std():.4f})")

best_name = max(cv_results, key=lambda k: cv_results[k]["mean_f1_macro"])
print(f"\nBest model by cross-validated f1_macro: {best_name}")

best_pipeline = Pipeline([("scaler", StandardScaler()), ("clf", candidates[best_name])])
best_pipeline.fit(X_train, y_train)

y_pred = best_pipeline.predict(X_test)
test_accuracy = accuracy_score(y_test, y_pred)
test_f1_macro = f1_score(y_test, y_pred, average="macro")
report = classification_report(
    y_test, y_pred, target_names=[CLASS_NAMES[c] for c in sorted(CLASS_NAMES)], output_dict=True
)
print(f"\nTest accuracy: {test_accuracy:.4f}  |  Test f1_macro: {test_f1_macro:.4f}")
print(classification_report(y_test, y_pred, target_names=[CLASS_NAMES[c] for c in sorted(CLASS_NAMES)]))

cm = confusion_matrix(y_test, y_pred, labels=sorted(CLASS_NAMES))
disp = ConfusionMatrixDisplay(cm, display_labels=[CLASS_NAMES[c] for c in sorted(CLASS_NAMES)])
fig, ax = plt.subplots(figsize=(5, 4.5))
disp.plot(ax=ax, cmap="Blues", colorbar=False)
plt.title(f"Confusion Matrix — {best_name}")
plt.tight_layout()
plt.savefig(STATIC_DIR / "confusion_matrix.png", dpi=150)
plt.close()

fig, ax = plt.subplots(figsize=(6, 4))
names = list(cv_results.keys())
means = [cv_results[n]["mean_f1_macro"] for n in names]
stds = [cv_results[n]["std_f1_macro"] for n in names]
colors = ["#2563eb" if n == best_name else "#93c5fd" for n in names]
ax.bar(names, means, yerr=stds, color=colors, capsize=4)
ax.set_ylabel("Cross-validated F1 (macro)")
ax.set_title("Model Comparison (5-fold CV)")
plt.xticks(rotation=15, ha="right")
plt.tight_layout()
plt.savefig(STATIC_DIR / "model_comparison.png", dpi=150)
plt.close()

if hasattr(best_pipeline.named_steps["clf"], "feature_importances_"):
    importances = best_pipeline.named_steps["clf"].feature_importances_
elif hasattr(best_pipeline.named_steps["clf"], "coef_"):
    importances = np.abs(best_pipeline.named_steps["clf"].coef_).mean(axis=0)
else:
    importances = np.ones(len(feature_names)) / len(feature_names)
importances = importances / importances.sum()

feature_stats = {
    fname: {"mean": float(df[fname].mean()), "std": float(df[fname].std())}
    for fname in feature_names
}

metadata = {
    "best_model": best_name,
    "feature_names": feature_names,
    "class_names": CLASS_NAMES,
    "feature_importances": dict(zip(feature_names, importances.tolist())),
    "feature_stats": feature_stats,
    "cv_results": cv_results,
    "test_metrics": {
        "accuracy": test_accuracy,
        "f1_macro": test_f1_macro,
        "classification_report": report,
        "confusion_matrix": cm.tolist(),
    },
    "class_distribution": {
        CLASS_NAMES[k]: int(v) for k, v in df["fetal_health"].value_counts().sort_index().items()
    },
}

joblib.dump(best_pipeline, ARTIFACTS_DIR / "model.joblib")
with open(ARTIFACTS_DIR / "metadata.json", "w") as f:
    json.dump(metadata, f, indent=2)

print(f"\nSaved model + metadata to {ARTIFACTS_DIR}")
