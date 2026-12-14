"""
API REST Flask connectée au modèle entraîné (model/trained_model.joblib).
Expose /health, /model-info, /predict et sert le frontend (frontend/).
"""

import json
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS


ROOT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT_DIR / "model" / "trained_model.joblib"
METRICS_PATH = ROOT_DIR / "results" / "metrics" / "evaluation_metrics.json"
FRONTEND_DIR = ROOT_DIR / "frontend"

ALLOWED_ORIGINS = {"usa", "japan", "europe"}
REQUIRED_FIELDS = [
    "cylinders",
    "displacement",
    "weight",
    "acceleration",
    "model_year",
    "origin",
]
NUMERIC_BOUNDS = {
    "cylinders": (3, 12),
    "displacement": (40.0, 600.0),
    "horsepower": (30.0, 400.0),
    "weight": (1000.0, 7000.0),
    "acceleration": (5.0, 35.0),
    "model_year": (65, 99),
}


def load_artifacts() -> tuple[Any, dict]:
    """Charge le pipeline scikit-learn sauvegardé et les métriques d'évaluation."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Modèle introuvable : {MODEL_PATH}. Exécutez d'abord src/train.py."
        )
    model = joblib.load(MODEL_PATH)
    metrics = {}
    if METRICS_PATH.exists():
        with open(METRICS_PATH, "r", encoding="utf-8") as f:
            metrics = json.load(f)
    return model, metrics


def classify_efficiency(mpg: float) -> dict[str, str]:
    """Classe la consommation prédite en catégorie lisible."""
    if mpg >= 30.0:
        return {"label": "Économique", "code": "eco"}
    if mpg >= 20.0:
        return {"label": "Modérée", "code": "moderate"}
    return {"label": "Élevée", "code": "high"}


def validate_payload(payload: Any) -> tuple[dict | None, list[str]]:
    """Valide et normalise le JSON reçu sur POST /predict."""
    if not isinstance(payload, dict):
        return None, ["Le corps de la requête doit être un objet JSON valide."]

    errors: list[str] = []
    for field in REQUIRED_FIELDS:
        if field not in payload or payload[field] is None or payload[field] == "":
            errors.append(f"Le champ obligatoire '{field}' est manquant.")

    if errors:
        return None, errors

    cleaned: dict[str, Any] = {}
    for field, (low, high) in NUMERIC_BOUNDS.items():
        raw_val = payload.get(field)
        if field == "horsepower" and (raw_val is None or raw_val == ""):
            cleaned[field] = None
            continue
        try:
            num_val = float(raw_val)
        except (TypeError, ValueError):
            errors.append(f"Le champ '{field}' doit être un nombre valide.")
            continue

        if not (low <= num_val <= high):
            errors.append(
                f"Le champ '{field}' ({num_val}) doit être compris entre {low} et {high}."
            )
            continue

        cleaned[field] = int(num_val) if field in {"cylinders", "model_year"} else num_val

    origin_val = str(payload.get("origin", "")).strip().lower()
    if origin_val not in ALLOWED_ORIGINS:
        errors.append(
            f"Le champ 'origin' doit être l'une des valeurs : {sorted(ALLOWED_ORIGINS)}."
        )
    else:
        cleaned["origin"] = origin_val

    if errors:
        return None, errors
    return cleaned, []


def create_app() -> Flask:
    """Construit et configure l'application Flask."""
    app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
    CORS(app)

    model, report = load_artifacts()

    @app.get("/")
    def serve_index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.get("/health")
    def health():
        return jsonify(
            {
                "status": "ok",
                "model_name": report.get("best_model_name", "Régression Polynomiale"),
                "metrics": report.get("best_model_metrics", {}),
            }
        )

    @app.get("/model-info")
    def model_info():
        return jsonify(
            {
                "model_name": report.get("best_model_name"),
                "metrics": report.get("best_model_metrics"),
                "model_comparison": report.get("model_comparison"),
                "origin_categories": report.get("origin_categories", sorted(ALLOWED_ORIGINS)),
                "feature_ranges": report.get("feature_ranges", {}),
                "numeric_bounds": NUMERIC_BOUNDS,
            }
        )

    @app.post("/predict")
    def predict():
        try:
            payload = request.get_json(silent=True)
            cleaned, errors = validate_payload(payload)
            if errors or cleaned is None:
                return jsonify({"error": "Données d'entrée invalides", "details": errors}), 400

            ordered_cols = [
                "cylinders",
                "displacement",
                "horsepower",
                "weight",
                "acceleration",
                "model_year",
                "origin",
            ]
            input_df = pd.DataFrame([{col: cleaned[col] for col in ordered_cols}])
            raw_pred = float(model.predict(input_df)[0])
            predicted_mpg = round(max(raw_pred, 1.0), 2)
            liters_per_100km = round(235.214583 / predicted_mpg, 2)
            efficiency = classify_efficiency(predicted_mpg)

            return jsonify(
                {
                    "predicted_mpg": predicted_mpg,
                    "liters_per_100km": liters_per_100km,
                    "efficiency_class": efficiency["label"],
                    "efficiency_code": efficiency["code"],
                    "model_name": report.get("best_model_name", "Régression Polynomiale"),
                    "input_features": cleaned,
                }
            )
        except Exception as exc:
            return jsonify({"error": "Erreur interne du serveur", "details": [str(exc)]}), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
