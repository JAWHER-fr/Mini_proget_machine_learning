"""
Module d'évaluation du modèle entraîné et de génération des graphiques diagnostiques
(comparaison des modèles, graphique résiduel, valeurs réelles vs prédites).
"""

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.train import train_models  # noqa: E402


FIGURES_DIR = ROOT_DIR / "results" / "figures"
METRICS_DIR = ROOT_DIR / "results" / "metrics"


def run_evaluation() -> dict:
    """Exécute l'évaluation complète, trace les graphiques et enregistre les métriques."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", font_scale=1.05)

    artifacts = train_models()
    df = artifacts["df"]
    X_train = artifacts["X_train"]
    X_test = artifacts["X_test"]
    y_test = artifacts["y_test"]
    results_df = artifacts["results_df"]
    fitted = artifacts["fitted_models"]
    best_name = artifacts["best_model_name"]
    best_pipeline = artifacts["best_pipeline"]

    y_pred_best = best_pipeline.predict(X_test)
    residuals = y_test.values - y_pred_best

    residual_stats = {
        "mean": round(float(np.mean(residuals)), 4),
        "std": round(float(np.std(residuals)), 4),
        "min": round(float(np.min(residuals)), 4),
        "max": round(float(np.max(residuals)), 4),
    }

    # Paramètres des modèles linéaires et polynomiaux
    lin_pipe = fitted["Régression Linéaire"]
    lin_names = lin_pipe.named_steps["preprocessor"].get_feature_names_out()
    lin_reg = lin_pipe.named_steps["regressor"]
    linear_params = {
        "intercept": round(float(lin_reg.intercept_), 4),
        "coefficients": {str(f): round(float(c), 4) for f, c in zip(lin_names, lin_reg.coef_)},
    }

    poly_pipe = fitted["Régression Polynomiale (deg=2, Ridge)"]
    poly_pre_names = poly_pipe.named_steps["preprocessor"].get_feature_names_out()
    poly_names = poly_pipe.named_steps["poly"].get_feature_names_out(poly_pre_names)
    poly_reg = poly_pipe.named_steps["regressor"]
    poly_top = sorted(zip(poly_names, poly_reg.coef_), key=lambda x: abs(x[1]), reverse=True)[:10]
    poly_params = {
        "intercept": round(float(poly_reg.intercept_), 4),
        "alpha": float(poly_reg.alpha),
        "n_poly_features": int(len(poly_names)),
        "top_10_coefficients": [{"feature": str(f), "coef": round(float(c), 4)} for f, c in poly_top],
    }

    # Figure 6 : Comparaison des modèles
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    plot_df = results_df.sort_values("RMSE", ascending=True)
    sns.barplot(data=plot_df, y="model", x="RMSE", hue="model", palette="Blues_d", legend=False, ax=axes[0])
    axes[0].set_title("Comparaison des modèles — RMSE (plus bas = meilleur)", fontweight="bold")
    axes[0].set_xlabel("RMSE (mpg)")
    axes[0].set_ylabel("")
    for p in axes[0].patches:
        w = p.get_width()
        axes[0].text(w + 0.05, p.get_y() + p.get_height() / 2, f"{w:.2f}", va="center")

    sns.barplot(data=plot_df, y="model", x="R2", hue="model", palette="Greens_d", legend=False, ax=axes[1])
    axes[1].set_title("Comparaison des modèles — Score R² (plus haut = meilleur)", fontweight="bold")
    axes[1].set_xlabel("Coefficient de détermination R²")
    axes[1].set_ylabel("")
    axes[1].set_xlim(0, 1.05)
    for p in axes[1].patches:
        w = p.get_width()
        axes[1].text(w + 0.01, p.get_y() + p.get_height() / 2, f"{w:.3f}", va="center")

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "06_comparaison_modeles.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Figure 7 : Graphique résiduel
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    sns.scatterplot(x=y_pred_best, y=residuals, color="#2563eb", alpha=0.75, s=55, ax=axes[0])
    axes[0].axhline(0, color="#dc2626", linestyle="--", linewidth=1.8, label="Résidu = 0")
    sns.regplot(
        x=y_pred_best,
        y=residuals,
        scatter=False,
        order=2,
        ci=None,
        color="#059669",
        line_kws={"linewidth": 1.8, "label": "Tendance quadratique"},
        ax=axes[0],
    )
    axes[0].set_title(f"Graphique résiduel — {best_name}", fontweight="bold")
    axes[0].set_xlabel("Valeurs prédites (mpg)")
    axes[0].set_ylabel("Résidus (y_réel - y_prédit)")
    axes[0].legend()

    sns.histplot(residuals, kde=True, bins=16, color="#0d9488", ax=axes[1])
    axes[1].axvline(0, color="#dc2626", linestyle="--", linewidth=1.8)
    axes[1].set_title("Distribution des résidus sur le jeu de test", fontweight="bold")
    axes[1].set_xlabel("Résidu (mpg)")
    axes[1].set_ylabel("Fréquence")

    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "07_graphique_residuel.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Figure 8 : Valeurs réelles vs Valeurs prédites
    fig, ax = plt.subplots(figsize=(7.5, 6))
    sns.scatterplot(x=y_test, y=y_pred_best, color="#1d4ed8", alpha=0.8, s=60, ax=ax)
    lims = [
        min(float(y_test.min()), float(y_pred_best.min())) - 2,
        max(float(y_test.max()), float(y_pred_best.max())) + 2,
    ]
    ax.plot(lims, lims, "--", color="#dc2626", linewidth=1.8, label="Prédiction parfaite (y = x)")
    ax.set_xlim(lims)
    ax.set_ylim(lims)
    best_row = results_df.iloc[0]
    ax.set_title(
        f"Valeurs réelles vs Prédites ({best_name})\nR² = {best_row['R2']:.4f} | RMSE = {best_row['RMSE']:.4f} mpg",
        fontweight="bold",
    )
    ax.set_xlabel("Valeurs réelles (mpg)")
    ax.set_ylabel("Valeurs prédites (mpg)")
    ax.legend()
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "08_reel_vs_predit.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    feature_ranges = {
        col: {
            "min": round(float(df[col].min()), 2),
            "max": round(float(df[col].max()), 2),
            "median": round(float(df[col].median()), 2),
        }
        for col in artifacts["numeric_features"]
    }

    report = {
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
        "numeric_features": artifacts["numeric_features"],
        "categorical_features": artifacts["categorical_features"],
        "origin_categories": sorted(df["origin"].unique().tolist()),
        "feature_ranges": feature_ranges,
        "model_comparison": results_df.to_dict(orient="records"),
        "best_model_name": best_name,
        "best_model_metrics": best_row.to_dict(),
        "residual_stats": residual_stats,
        "linear_regression_params": linear_params,
        "polynomial_ridge_params": poly_params,
    }

    results_df.to_csv(METRICS_DIR / "model_comparison.csv", index=False, encoding="utf-8")
    with open(METRICS_DIR / "evaluation_metrics.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"\nGraphiques d'évaluation générés dans : {FIGURES_DIR}")
    print(f"Métriques enregistrées dans : {METRICS_DIR}")
    return report


if __name__ == "__main__":
    run_evaluation()
