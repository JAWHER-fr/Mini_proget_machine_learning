"""
Module d'entraînement et de sélection du modèle de Machine Learning.
Compare plusieurs algorithmes par validation croisée 5-fold et sauvegarde
le meilleur pipeline dans model/trained_model.joblib via Joblib.
"""

import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.tree import DecisionTreeRegressor

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.preprocessing import (  # noqa: E402
    CATEGORICAL_FEATURES,
    NUMERIC_FEATURES,
    build_preprocessor,
    load_dataset,
    split_data,
)

MODEL_PATH = ROOT_DIR / "model" / "trained_model.joblib"


def build_candidate_pipelines() -> dict[str, Pipeline]:
    """Construit les 5 pipelines candidats à comparer."""
    return {
        "Régression Linéaire": Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                ("regressor", LinearRegression()),
            ]
        ),
        "Régression Polynomiale (deg=2, Ridge)": Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                ("poly", PolynomialFeatures(degree=2, include_bias=False)),
                ("regressor", Ridge(alpha=5.0, random_state=42)),
            ]
        ),
        "K-Nearest Neighbors (KNN, k=7)": Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                ("regressor", KNeighborsRegressor(n_neighbors=7, weights="distance")),
            ]
        ),
        "Arbre de Décision (max_depth=5)": Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                ("regressor", DecisionTreeRegressor(max_depth=5, min_samples_leaf=4, random_state=42)),
            ]
        ),
        "Random Forest (200 arbres)": Pipeline(
            steps=[
                ("preprocessor", build_preprocessor()),
                ("regressor", RandomForestRegressor(n_estimators=200, max_depth=10, random_state=42)),
            ]
        ),
    }


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    """Calcule MAE, MSE, RMSE et R2."""
    mae = float(mean_absolute_error(y_true, y_pred))
    mse = float(mean_squared_error(y_true, y_pred))
    rmse = float(np.sqrt(mse))
    r2 = float(r2_score(y_true, y_pred))
    return {
        "MAE": round(mae, 4),
        "MSE": round(mse, 4),
        "RMSE": round(rmse, 4),
        "R2": round(r2, 4),
    }


def train_models() -> dict:
    """Entraîne tous les modèles candidats et sauvegarde le meilleur pipeline."""
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    df = load_dataset()
    X_train, X_test, y_train, y_test = split_data(df)

    cv = KFold(n_splits=5, shuffle=True, random_state=42)
    candidates = build_candidate_pipelines()
    rows = []
    fitted = {}

    for name, pipeline in candidates.items():
        cv_r2 = cross_val_score(pipeline, X_train, y_train, cv=cv, scoring="r2")
        cv_rmse = -cross_val_score(
            pipeline, X_train, y_train, cv=cv, scoring="neg_root_mean_squared_error"
        )
        pipeline.fit(X_train, y_train)
        y_pred_test = pipeline.predict(X_test)
        metrics = compute_metrics(y_test.values, y_pred_test)
        rows.append(
            {
                "model": name,
                "CV_R2_mean": round(float(cv_r2.mean()), 4),
                "CV_RMSE_mean": round(float(cv_rmse.mean()), 4),
                **metrics,
            }
        )
        fitted[name] = pipeline

    results_df = pd.DataFrame(rows).sort_values("CV_RMSE_mean", ascending=True).reset_index(drop=True)
    best_name = str(results_df.iloc[0]["model"])
    best_pipeline = fitted[best_name]

    joblib.dump(best_pipeline, MODEL_PATH)
    print("=" * 76)
    print(f"Modèles entraînés ({len(X_train)} train / {len(X_test)} test)")
    print("=" * 76)
    print(results_df.to_string(index=False))
    print(f"\nMeilleur modèle (CV) : {best_name}")
    print(f"Sauvegardé dans : {MODEL_PATH}")

    return {
        "df": df,
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
        "results_df": results_df,
        "fitted_models": fitted,
        "best_model_name": best_name,
        "best_pipeline": best_pipeline,
        "numeric_features": NUMERIC_FEATURES,
        "categorical_features": CATEGORICAL_FEATURES,
    }


if __name__ == "__main__":
    train_models()
