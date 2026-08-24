# Setup Guide — Fetal Health Classification

Step-by-step instructions to get the full stack (ML training → FastAPI backend →
React frontend) running from a clean machine. Tested with Python 3.9.6, Node
v24.19.0 / npm 11.17.0 on macOS — any Python 3.9+ and Node 18+ should work.

---

## 0. Prerequisites

| Tool | Minimum version | Check with |
|---|---|---|
| Python | 3.9+ | `python3 --version` |
| pip | any recent | `pip3 --version` |
| Node.js | 18+ | `node --version` |
| npm | 9+ | `npm --version` |

If any are missing:
- **Python** — [python.org/downloads](https://www.python.org/downloads/) (or `brew install python3` on macOS).
- **Node/npm** — [nodejs.org](https://nodejs.org/) (LTS installer includes npm).

---

## 1. Project Layout (what you're setting up)

```
project-root/
├── data/fetal_health.csv     # dataset (already included, no download needed)
├── backend/                  # Python: trains the model + serves the API
└── frontend/                 # React (Vite): the UI, built into static files
```

The backend does two jobs: (a) `train.py` builds the ML model once and saves it
to `backend/artifacts/`, and (b) `app.py` runs the FastAPI server that both
answers `/api/predict` **and** serves the frontend's built files — so in
production there's only **one process** to run.

---

## 2. Backend Setup

Open a terminal in the project root.

```bash
cd backend

# 1. (Recommended) create an isolated virtual environment
python3 -m venv venv

# 2. Activate it
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows (cmd/PowerShell)

# 3. Install Python dependencies
pip install -r requirements.txt
```

This installs: `pandas`, `numpy`, `scikit-learn`, `matplotlib`, `joblib`,
`fastapi`, `uvicorn[standard]`.

### 2a. Train the model

```bash
python3 train.py
```

This reads `../data/fetal_health.csv`, runs the 5-fold cross-validation
comparison across the 4 candidate models, picks the best one, and writes:
- `backend/artifacts/model.joblib` — the trained pipeline (scaler + classifier)
- `backend/artifacts/metadata.json` — feature list, metrics, class names
- `backend/static/confusion_matrix.png`, `backend/static/model_comparison.png` — charts

You only need to re-run this if `train.py` or the dataset changes — the
saved artifacts are reused on every server start otherwise.

---

## 3. Frontend Setup

Open a **second terminal** (keep the backend venv terminal separate), in the
project root.

```bash
cd frontend
npm install
npm run build
```

`npm install` pulls in React 19 + Vite. `npm run build` compiles the app into
`frontend/dist/` — these are the static files `app.py` will serve.

---

## 4. Run the Full App (production mode — one process)

Back in the **backend** terminal (venv still active):

```bash
cd backend        # if not already there
python3 -m uvicorn app:app --reload
```

Open **http://127.0.0.1:8000** in a browser. You should see the Predict /
Model Performance tabs. The interactive API docs are at
**http://127.0.0.1:8000/docs**.

---

## 5. Development Mode (frontend hot-reload)

Useful while editing frontend code, so changes appear instantly without
rebuilding.

**Terminal 1 — backend** (as in step 4, keep it running):
```bash
cd backend && python3 -m uvicorn app:app --reload
```

**Terminal 2 — frontend dev server**:
```bash
cd frontend
npm run dev
```

Open the URL Vite prints (usually `http://localhost:5173`). Its `vite.config.js`
proxies `/api` and `/charts` requests to the backend on port 8000, so both
must be running at the same time.

---

## 6. Quick Verification Checklist

- [ ] `python3 train.py` completes and creates files under `backend/artifacts/`
- [ ] `npm run build` completes and creates `frontend/dist/`
- [ ] `http://127.0.0.1:8000` loads the UI
- [ ] Clicking a sample case (Normal/Suspect/Pathological) fills the form and predicting returns a result
- [ ] "Model Performance" tab shows the metrics table and charts
- [ ] `http://127.0.0.1:8000/docs` loads the FastAPI Swagger UI

---

## 7. Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| `ModuleNotFoundError` on backend start | venv not activated, or `pip install -r requirements.txt` not run in that venv |
| `command not found: python3` | Use `python` instead, or install Python from python.org |
| Port 8000 already in use | Another process is using it — stop it, or run `uvicorn app:app --reload --port 8001` |
| Frontend shows a blank/old page | Re-run `npm run build` after any frontend code change (production mode doesn't hot-reload) |
| `npm install` fails on Node version errors | Upgrade Node to 18+ (`node --version` to check) |
| Predict tab errors / 404 on `/api/predict` | Backend not running, or `frontend/dist` wasn't rebuilt after a backend restart |
| Model Performance tab empty | `train.py` hasn't been run yet — `backend/artifacts/metadata.json` is missing |
| CORS errors in dev mode | Make sure you're opening the **Vite** URL (5173), not 8000, so the proxy in `vite.config.js` applies |

---

## 8. Resetting / Retraining

To retrain from scratch (e.g., after changing `train.py` or the dataset):

```bash
cd backend
rm -rf artifacts static/confusion_matrix.png static/model_comparison.png
python3 train.py
```

Restart uvicorn afterward to pick up the new model.
