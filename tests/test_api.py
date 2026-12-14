"""Tests unitaires et d'intégration de l'API Flask (api/app.py)."""

import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from api.app import app  # noqa: E402


class TestMpgApi(unittest.TestCase):
    """Vérifie les endpoints REST et la gestion des erreurs."""

    def setUp(self):
        self.client = app.test_client()

    def test_health_endpoint(self):
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["status"], "ok")

    def test_model_info_endpoint(self):
        resp = self.client.get("/model-info")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(sorted(data["origin_categories"]), ["europe", "japan", "usa"])

    def test_predict_valid_japanese_compact(self):
        resp = self.client.post(
            "/predict",
            json={
                "cylinders": 4,
                "displacement": 97,
                "horsepower": 75,
                "weight": 2150,
                "acceleration": 16.5,
                "model_year": 81,
                "origin": "japan",
            },
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertAlmostEqual(data["predicted_mpg"], 35.06, places=2)

    def test_predict_valid_usa_muscle_car(self):
        resp = self.client.post(
            "/predict",
            json={
                "cylinders": 8,
                "displacement": 350,
                "horsepower": 165,
                "weight": 4200,
                "acceleration": 11.5,
                "model_year": 71,
                "origin": "usa",
            },
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertAlmostEqual(data["predicted_mpg"], 14.35, places=2)

    def test_predict_missing_horsepower_imputed(self):
        resp = self.client.post(
            "/predict",
            json={
                "cylinders": 4,
                "displacement": 110,
                "horsepower": None,
                "weight": 2300,
                "acceleration": 15.5,
                "model_year": 78,
                "origin": "europe",
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertGreater(resp.get_json()["predicted_mpg"], 15.0)

    def test_predict_invalid_origin_returns_400(self):
        resp = self.client.post(
            "/predict",
            json={
                "cylinders": 4,
                "displacement": 120,
                "horsepower": 85,
                "weight": 2400,
                "acceleration": 15.0,
                "model_year": 79,
                "origin": "mars",
            },
        )
        self.assertEqual(resp.status_code, 400)

    def test_predict_missing_required_field_returns_400(self):
        resp = self.client.post(
            "/predict",
            json={"cylinders": 4, "displacement": 120, "origin": "japan"},
        )
        self.assertEqual(resp.status_code, 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
