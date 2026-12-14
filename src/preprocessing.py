"""
Module de chargement, d'analyse exploratoire (EDA) et de prétraitement des données.
Jeu de données : Auto MPG (398 véhicules, 9 variables).
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


ROOT_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = ROOT_DIR / "dataset" / "auto_mpg.csv"
FIGURES_DIR = ROOT_DIR / "results" / "figures"
METRICS_DIR = ROOT_DIR / "results" / "metrics"

NUMERIC_FEATURES = [
    "cylinders",
    "displacement",
    "horsepower",
    "weight",
    "acceleration",
    "model_year",
]
CATEGORICAL_FEATURES = ["origin"]
TARGET_COL = "mpg"


def load_dataset(path: Path = DATASET_PATH) -> pd.DataFrame:
    """Charge le jeu de données Auto MPG depuis dataset/auto_mpg.csv."""
    if not path.exists():
        df = sns.load_dataset("mpg")
        path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(path, index=False)
        return df
    return pd.read_csv(path)


def split_data(df: pd.DataFrame, test_size: float = 0.20, random_state: int = 42):
    """Sépare les variables explicatives et la cible en train/test."""
    X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y = df[TARGET_COL]
    return train_test_split(X, y, test_size=test_size, random_state=random_state)


def build_preprocessor() -> ColumnTransformer:
    """Construit le ColumnTransformer anti-fuite (imputation, scaling, encodage)."""
    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_transformer = Pipeline(
        steps=[
            ("onehot", OneHotEncoder(drop="first", handle_unknown="ignore")),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, NUMERIC_FEATURES),
            ("cat", categorical_transformer, CATEGORICAL_FEATURES),
        ]
    )


def run_eda() -> dict:
    """Exécute l'analyse exploratoire complète et génère les graphiques Seaborn."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="muted", font_scale=1.05)

    df = load_dataset()
    missing = df.isnull().sum()
    desc = df.describe().round(2)
    corr_cols = [TARGET_COL] + NUMERIC_FEATURES
    corr_matrix = df[corr_cols].corr().round(4)

    print("=" * 72)
    print("ANALYSE EXPLORATOIRE DES DONNÉES — AUTO MPG")
    print("=" * 72)
    print(f"Observations : {df.shape[0]} | Variables : {df.shape[1]} | Doublons : {df.duplicated().sum()}")
    print("\nTypes de variables :")
    print(df.dtypes)
    print("\nValeurs manquantes :")
    print(missing)
    print("\nCorrélations avec mpg :")
    print(corr_matrix[TARGET_COL].sort_values(ascending=False))

    # Figure 1 : Distribution et boîte à moustaches de mpg
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    sns.histplot(df[TARGET_COL], kde=True, bins=22, color="#2563eb", ax=axes[0])
    axes[0].axvline(df[TARGET_COL].mean(), color="#dc2626", linestyle="--", linewidth=1.8,
                    label=f"Moyenne = {df[TARGET_COL].mean():.2f}")
    axes[0].axvline(df[TARGET_COL].median(), color="#059669", linestyle="-.", linewidth=1.8,
                    label=f"Médiane = {df[TARGET_COL].median():.2f}")
    axes[0].set_title("Distribution de la consommation (mpg)", fontweight="bold")
    axes[0].set_xlabel("Consommation (Miles Per Gallon)")
    axes[0].set_ylabel("Fréquence")
    axes[0].legend()

    sns.boxplot(x=df[TARGET_COL], color="#60a5fa", ax=axes[1])
    axes[1].set_title("Boîte à moustaches de la variable cible (mpg)", fontweight="bold")
    axes[1].set_xlabel("Consommation (mpg)")
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "01_distribution_mpg.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Figure 2 : Matrice de corrélation
    fig, ax = plt.subplots(figsize=(8.5, 6.5))
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
    sns.heatmap(
        corr_matrix,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0,
        vmin=-1,
        vmax=1,
        square=True,
        linewidths=0.6,
        mask=mask,
        ax=ax,
    )
    ax.set_title("Matrice de corrélation de Pearson (variables numériques)", fontweight="bold", pad=12)
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "02_correlation_heatmap.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Figure 3 : Relations bivariées clés
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 9.5))
    scatter_features = [
        ("weight", "Poids du véhicule (lbs)"),
        ("horsepower", "Puissance moteur (ch)"),
        ("displacement", "Cylindrée (cu. in.)"),
        ("model_year", "Année du modèle (19xx)"),
    ]
    for ax, (col, xlabel) in zip(axes.flat, scatter_features):
        sns.scatterplot(data=df, x=col, y=TARGET_COL, hue="origin", palette="deep", alpha=0.75, s=45, ax=ax)
        sns.regplot(
            data=df,
            x=col,
            y=TARGET_COL,
            scatter=False,
            order=2 if col in {"weight", "horsepower", "displacement"} else 1,
            color="#111827",
            line_kws={"linewidth": 1.8, "linestyle": "--"},
            ax=ax,
        )
        ax.set_title(f"mpg vs {col} (r = {corr_matrix.loc[col, TARGET_COL]:.2f})", fontweight="bold")
        ax.set_xlabel(xlabel)
        ax.set_ylabel("mpg")
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "03_relations_bivariees.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Figure 4 : Variables catégorielles et discrètes
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
    sns.boxplot(data=df, x="origin", y=TARGET_COL, hue="origin", palette="Set2", legend=False, ax=axes[0])
    axes[0].set_title("Consommation (mpg) selon l'origine", fontweight="bold")
    axes[0].set_xlabel("Origine du constructeur")
    axes[0].set_ylabel("Consommation (mpg)")

    sns.boxplot(data=df, x="cylinders", y=TARGET_COL, hue="cylinders", palette="coolwarm", legend=False, ax=axes[1])
    axes[1].set_title("Consommation (mpg) selon le nombre de cylindres", fontweight="bold")
    axes[1].set_xlabel("Nombre de cylindres")
    axes[1].set_ylabel("Consommation (mpg)")
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "04_variables_categorielles.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Figure 5 : Pairplot Seaborn
    pair_cols = ["mpg", "weight", "horsepower", "displacement", "acceleration", "origin"]
    pair_grid = sns.pairplot(
        df[pair_cols].dropna(),
        hue="origin",
        diag_kind="kde",
        corner=True,
        plot_kws={"alpha": 0.65, "s": 28},
    )
    pair_grid.fig.suptitle("Pairplot des variables principales par origine", y=1.02, fontweight="bold")
    pair_grid.savefig(FIGURES_DIR / "05_pairplot_seaborn.png", dpi=150, bbox_inches="tight")
    plt.close(pair_grid.fig)

    summary = {
        "n_rows": int(df.shape[0]),
        "n_cols": int(df.shape[1]),
        "duplicates": int(df.duplicated().sum()),
        "missing_values": {col: int(missing[col]) for col in df.columns},
        "dtypes": {col: str(df[col].dtype) for col in df.columns},
        "describe": desc.to_dict(),
        "origin_counts": {k: int(v) for k, v in df["origin"].value_counts().items()},
        "cylinders_counts": {str(k): int(v) for k, v in df["cylinders"].value_counts().sort_index().items()},
        "target_correlations": {k: float(v) for k, v in corr_matrix[TARGET_COL].items()},
    }

    with open(METRICS_DIR / "eda_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    return summary


if __name__ == "__main__":
    run_eda()
