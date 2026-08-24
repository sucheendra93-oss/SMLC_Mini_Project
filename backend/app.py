import json
from pathlib import Path

import joblib
import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, create_model

BASE_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = BASE_DIR / "artifacts"
STATIC_DIR = BASE_DIR / "static"
FRONTEND_DIST = BASE_DIR.parent / "frontend" / "dist"

model = joblib.load(ARTIFACTS_DIR / "model.joblib")
with open(ARTIFACTS_DIR / "metadata.json") as f:
    metadata = json.load(f)

FEATURE_NAMES = metadata["feature_names"]
CLASS_NAMES = {int(k): v for k, v in metadata["class_names"].items()}
FEATURE_IMPORTANCES = metadata["feature_importances"]
FEATURE_STATS = metadata["feature_stats"]

PredictRequest = create_model(
    "PredictRequest", **{name: (float, ...) for name in FEATURE_NAMES}
)

app = FastAPI(title="Fetal Health Classification API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def top_contributing_features(feature_values: dict, top_n: int = 5):
    contributions = []
    for name, value in feature_values.items():
        mean = FEATURE_STATS[name]["mean"]
        std = FEATURE_STATS[name]["std"] or 1.0
        z_score = abs(value - mean) / std
        score = z_score * FEATURE_IMPORTANCES[name]
        contributions.append(
            {
                "feature": name,
                "value": value,
                "typical_mean": round(mean, 2),
                "deviation_score": round(float(score), 4),
            }
        )
    contributions.sort(key=lambda c: c["deviation_score"], reverse=True)
    return contributions[:top_n]


@app.post("/api/predict")
def predict(payload: PredictRequest):
    feature_values = payload.model_dump()
    x = np.array([[feature_values[name] for name in FEATURE_NAMES]])

    prediction = int(model.predict(x)[0])
    probabilities = model.predict_proba(x)[0]
    class_order = list(model.named_steps["clf"].classes_)

    prob_by_class = {
        CLASS_NAMES[int(cls)]: round(float(p), 4)
        for cls, p in zip(class_order, probabilities)
    }

    return {
        "prediction": prediction,
        "prediction_label": CLASS_NAMES[prediction],
        "probabilities": prob_by_class,
        "top_contributing_features": top_contributing_features(feature_values),
    }


@app.get("/api/model-info")
def model_info():
    return {
        "best_model": metadata["best_model"],
        "feature_names": FEATURE_NAMES,
        "class_names": CLASS_NAMES,
        "class_distribution": metadata["class_distribution"],
        "cv_results": metadata["cv_results"],
        "test_metrics": metadata["test_metrics"],
        "feature_importances": FEATURE_IMPORTANCES,
    }


@app.get("/api/feature-info")
def feature_info():
    return {"feature_names": FEATURE_NAMES, "feature_stats": FEATURE_STATS}


app.mount("/charts", StaticFiles(directory=STATIC_DIR), name="charts")

if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
else:

    @app.get("/")
    def frontend_not_built():
        raise HTTPException(
            status_code=503,
            detail="Frontend not built yet. Run `npm run build` inside the frontend/ folder.",
        )
