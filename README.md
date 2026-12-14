# Mini-Projet Machine Learning — Prédiction Auto MPG

**Institut Supérieur d'Informatique du Kef (ISI Kef)**  
Étudiant : **Jawher DRIDI** • Filière : **L3 — Groupe C** • AU : **2025-2026**  
Matière : **Machine Learning** • Enseignante : **Mme Raouia BOUABDALLAH**

---

## Description du projet

Ce projet implémente une solution complète de Machine Learning de bout en bout pour prédire la consommation de carburant des véhicules (**MPG — Miles Per Gallon**) et son équivalent en **L/100 km** à partir de leurs caractéristiques techniques.

Il couvre toutes les étapes du cahier des charges :
1. Analyse exploratoire des données (EDA) et visualisations Seaborn/Matplotlib.
2. Prétraitement anti-fuite (`ColumnTransformer` : imputation médiane, `StandardScaler`, `OneHotEncoder`).
3. Comparaison de 5 modèles (Régression Linéaire, Régression Polynomiale deg=2 Ridge, KNN, Arbre de Décision, Random Forest) et sauvegarde du modèle retenu via `joblib`.
4. Évaluation sur jeu de test (MAE, MSE, RMSE, R²) et analyse du graphique résiduel.
5. Déploiement via une API REST Flask (`POST /predict`, `GET /health`, `GET /model-info`).
6. Interface web responsive (`HTML/CSS/JS`) connectée en temps réel à l'API Flask.

---

## Technologies utilisées

- **Langage** : Python 3.11
- **Data & Visualisation** : Pandas, NumPy, Seaborn, Matplotlib
- **Machine Learning & Sérialisation** : Scikit-learn, Joblib
- **Backend API** : Flask, Flask-CORS
- **Frontend** : HTML5, CSS3, JavaScript (Fetch API)
- **Rapport PDF** : ReportLab

---

## Architecture du projet

```text
ML_Mini_Project/
├── dataset/
│   └── auto_mpg.csv                  # Jeu de données Auto MPG (398 x 9)
├── src/
│   ├── __init__.py
│   ├── preprocessing.py              # Chargement, EDA, split et ColumnTransformer
│   ├── train.py                      # Entraînement, CV 5-fold et sauvegarde Joblib
│   ├── evaluation.py                 # Métriques test, graphique résiduel et figures
│   └── generate_report.py            # Génération automatique de RAPPORT_FINAL.pdf
├── model/
│   └── trained_model.joblib          # Pipeline ML entraîné sauvegardé
├── api/
│   └── app.py                        # API REST Flask + serveur frontend
├── frontend/
│   ├── index.html                    # Interface utilisateur
│   ├── style.css                     # Styles responsives
│   └── script.js                     # Communication JSON avec l'API
├── results/
│   ├── figures/                      # Graphiques EDA et évaluation (PNG)
│   └── metrics/                      # Métriques JSON et CSV
├── docs/
│   └── API_DOCUMENTATION.md          # Spécification des endpoints
├── tests/
│   └── test_api.py                   # Tests unitaires et d'intégration Flask
├── RAPPORT_FINAL.pdf                 # Rapport universitaire complet
├── PRESENTATION_GUIDE.txt            # Guide simple de préparation à la soutenance
├── requirements.txt                  # Dépendances Python
├── .gitignore
└── README.md
```

---

## Source du jeu de données

- **Jeu de données** : Auto MPG (UCI Machine Learning Repository / `seaborn.load_dataset("mpg")`), sauvegardé localement dans `dataset/auto_mpg.csv` (398 véhicules, 9 colonnes).

---

## Installation

```powershell
cd ML_Mini_Project
pip install -r requirements.txt
```

---

## Entraînement, évaluation et génération du rapport

```powershell
# 1. Analyse exploratoire (EDA) -> génère les figures EDA et eda_summary.json
python src/preprocessing.py

# 2. Entraînement + comparaison + évaluation -> génère trained_model.joblib, graphiques et métriques
python src/evaluation.py

# 3. (Optionnel) Régénérer le rapport PDF
python src/generate_report.py
```

---

## Lancement de l'API Flask et de l'application web

```powershell
python api/app.py
```

Ouvrez ensuite **`http://127.0.0.1:5000`** dans votre navigateur :
- Le backend sert l'application web sur `/` et répond aux appels `POST /predict` en utilisant réellement `model/trained_model.joblib`.

---

## Tester l'API

### Via la suite de tests automatisés
```powershell
python tests/test_api.py
```

### Via PowerShell (serveur lancé)
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:5000/health" -Method Get

Invoke-RestMethod -Uri "http://127.0.0.1:5000/predict" -Method Post -ContentType "application/json" -Body '{"cylinders":4,"displacement":97,"horsepower":75,"weight":2150,"acceleration":16.5,"model_year":81,"origin":"japan"}'
```

---

## Utilisation de l'application web

1. Choisissez un profil rapide (**Citadine Japonaise**, **Berline Européenne**, **Muscle Car USA**) ou saisissez vos propres valeurs.
2. Cliquez sur **« Prédire la consommation »**.
3. Consultez le MPG prédit, l'équivalent en L/100 km, la classe d'efficacité, la jauge visuelle, les JSON échangés et l'historique de comparaison.
