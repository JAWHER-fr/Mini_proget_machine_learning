# Documentation Technique de l'API — Prédiction Auto MPG

- **Framework** : Flask + Flask-CORS
- **URL locale** : `http://127.0.0.1:5000`
- **Modèle chargé** : `model/trained_model.joblib` (`Régression Polynomiale (deg=2, Ridge)`)

## Endpoints

### `GET /`
Sert l'application web (`frontend/index.html`).

### `GET /health`
Vérifie l'état de santé de l'API et retourne les métriques du modèle.

### `GET /model-info`
Retourne le tableau comparatif, les bornes de validation et les catégories d'`origin`.

### `POST /predict`
Retourne la prédiction réelle calculée par `trained_model.joblib`.

**Exemple de requête :**
```json
{
  "cylinders": 4,
  "displacement": 97,
  "horsepower": 75,
  "weight": 2150,
  "acceleration": 16.5,
  "model_year": 81,
  "origin": "japan"
}
```

**Exemple de réponse (`200 OK`) :**
```json
{
  "predicted_mpg": 35.06,
  "liters_per_100km": 6.71,
  "efficiency_class": "Économique",
  "efficiency_code": "eco",
  "model_name": "Régression Polynomiale (deg=2, Ridge)",
  "input_features": {
    "cylinders": 4,
    "displacement": 97.0,
    "horsepower": 75.0,
    "weight": 2150.0,
    "acceleration": 16.5,
    "model_year": 81,
    "origin": "japan"
  }
}
```
