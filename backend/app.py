"""
Flask backend for the Mall Customer Segmentation website.

Run from the project root:
    python backend/app.py
Then open http://127.0.0.1:5000
"""
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
FRONTEND_DIR = ROOT / "frontend"
sys.path.append(str(SRC_DIR))

from config import FEATURES, MODEL_DIR, OUTPUT_DIR  # noqa: E402

MODEL_PATH = MODEL_DIR / "mall_customer_kmeans.joblib"
SEGMENTS_CSV = OUTPUT_DIR / "customer_segments.csv"
PROFILES_CSV = OUTPUT_DIR / "cluster_profiles.csv"
EVAL_CSV = OUTPUT_DIR / "cluster_evaluation.csv"

app = Flask(__name__, static_folder=None)
CORS(app)  # lets the frontend call the API even when served from another port


def ensure_outputs():
    """Run the ML pipeline if the model or outputs are missing or unreadable."""
    needed = [MODEL_PATH, SEGMENTS_CSV, PROFILES_CSV, EVAL_CSV]
    try:
        if all(p.exists() for p in needed):
            return joblib.load(MODEL_PATH)
    except Exception as exc:  # e.g. scikit-learn version mismatch
        print(f"Saved model could not be loaded ({exc}); retraining...")
    print("Running the training pipeline (first start only)...")
    from data_cleaning import clean_data
    from kmeans_clustering import train_clustering
    clean_data()
    train_clustering()
    return joblib.load(MODEL_PATH)


def name_segment(income, spending):
    """Give each cluster a business-friendly name from its average profile."""
    inc = "low" if income < 40 else "high" if income > 65 else "mid"
    spd = "low" if spending < 35 else "high" if spending > 65 else "mid"
    names = {
        ("low", "high"): "Budget Enthusiasts",
        ("high", "high"): "Premium Shoppers",
        ("low", "low"): "Careful Budget Shoppers",
        ("high", "low"): "Affluent Savers",
        ("mid", "mid"): "Standard Customers",
    }
    return names.get((inc, spd), f"{inc.title()} income, {spd} spending")


BUNDLE = ensure_outputs()
MODEL, SCALER = BUNDLE["model"], BUNDLE["scaler"]
SEGMENTS = pd.read_csv(SEGMENTS_CSV)
PROFILES = pd.read_csv(PROFILES_CSV)
EVALUATION = pd.read_csv(EVAL_CSV)
PROFILES["Segment_Name"] = [
    name_segment(r.Average_Income_k, r.Average_Spending) for r in PROFILES.itertuples()
]
SEGMENT_NAMES = dict(zip(PROFILES["Cluster"], PROFILES["Segment_Name"]))


# ---------------- API ----------------
@app.get("/api/health")
def health():
    return jsonify(status="ok", customers=len(SEGMENTS), clusters=int(MODEL.n_clusters))


@app.get("/api/summary")
def summary():
    return jsonify(
        total_customers=int(len(SEGMENTS)),
        clusters=int(MODEL.n_clusters),
        average_age=round(float(SEGMENTS["Age"].mean()), 1),
        average_income_k=round(float(SEGMENTS["Annual Income (k$)"].mean()), 1),
        average_spending=round(float(SEGMENTS["Spending Score (1-100)"].mean()), 1),
        gender=SEGMENTS["Gender"].value_counts().to_dict(),
    )


@app.get("/api/profiles")
def profiles():
    return jsonify(PROFILES.to_dict(orient="records"))


@app.get("/api/evaluation")
def evaluation():
    return jsonify(EVALUATION.round(4).to_dict(orient="records"))


@app.get("/api/customers")
def customers():
    df = SEGMENTS.rename(columns={
        "Annual Income (k$)": "Income", "Spending Score (1-100)": "Spending"})
    gender = request.args.get("gender")
    cluster = request.args.get("cluster")
    if gender:
        df = df[df["Gender"].str.lower() == gender.lower()]
    if cluster not in (None, ""):
        df = df[df["Cluster"] == int(cluster)]
    df = df.assign(Segment=df["Cluster"].map(SEGMENT_NAMES))
    return jsonify(df.to_dict(orient="records"))


@app.post("/api/predict")
def predict():
    data = request.get_json(silent=True) or {}
    try:
        age = float(data["age"])
        income = float(data["income"])
        spending = float(data["spending"])
    except (KeyError, TypeError, ValueError):
        return jsonify(error="Send age, income and spending as numbers."), 400
    if not (10 <= age <= 100) or income < 0 or not (1 <= spending <= 100):
        return jsonify(error="Age must be 10-100, income 0 or more, spending 1-100."), 400

    row = pd.DataFrame([[age, income, spending]], columns=FEATURES)
    scaled = SCALER.transform(row)
    cluster = int(MODEL.predict(scaled)[0])
    distances = np.linalg.norm(MODEL.cluster_centers_ - scaled, axis=1)
    profile = PROFILES[PROFILES["Cluster"] == cluster].iloc[0].to_dict()
    return jsonify(
        cluster=cluster,
        segment=SEGMENT_NAMES[cluster],
        distance_to_center=round(float(distances[cluster]), 3),
        profile=profile,
    )


# ---------------- Frontend ----------------
@app.get("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/<path:filename>")
def frontend_files(filename):
    return send_from_directory(FRONTEND_DIR, filename)


if __name__ == "__main__":
    print("\nWebsite running at: http://127.0.0.1:5000\n")
    app.run(host="127.0.0.1", port=5000, debug=False)
