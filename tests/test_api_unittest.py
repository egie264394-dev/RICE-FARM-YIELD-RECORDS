
import importlib
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from config import Config


class TestRiceFarmAPI(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.original_database = Config.DATABASE
        cls.temp_directory = tempfile.TemporaryDirectory()
        Config.DATABASE = str(
            Path(cls.temp_directory.name) / "test_rice_farm.db"
        )

        import app as app_module
        cls.app_module = importlib.reload(app_module)

    @classmethod
    def tearDownClass(cls):
        Config.DATABASE = cls.original_database
        importlib.reload(cls.app_module)
        cls.temp_directory.cleanup()

    def setUp(self):
        self.app = self.app_module.create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def create_farm(self):
        return self.client.post(
            "/api/farms",
            json={
                "farm_name": "Unittest Farm",
                "owner_name": "Test Owner",
                "location": "Lingayen",
                "area_hectares": 2.5
            }
        )

    def create_season(self, farm_id):
        return self.client.post(
            "/api/seasons",
            json={
                "farm_id": farm_id,
                "season_type": "Wet Season",
                "crop_year": 2026,
                "planting_date": "2026-06-01",
                "harvest_date": "2026-10-15",
                "harvested_kg": 10000
            }
        )

    def create_input_cost(self, season_id):
        return self.client.post(
            "/api/input-costs",
            json={
                "season_id": season_id,
                "category": "Seed",
                "amount": 1500,
                "description": "Test seed expense"
            }
        )

    # ==========================================
    # API HOME AND GET TESTS
    # ==========================================

    def test_api_home(self):
        response = self.client.get("/api/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["success"])

    def test_get_farms(self):
        response = self.client.get("/api/farms")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["success"])

    def test_get_seasons(self):
        response = self.client.get("/api/seasons")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["success"])

    def test_get_input_costs(self):
        response = self.client.get("/api/input-costs")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["success"])

    def test_get_yield(self):
        response = self.client.get("/api/yield")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["success"])

    def test_get_analytics(self):
        response = self.client.get("/api/analytics")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["success"])

    def test_get_nonexistent_farm(self):
        response = self.client.get("/api/farms/99999")
        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.get_json()["success"])

    # ==========================================
    # FARM POST TESTS
    # ==========================================

    def test_create_farm_missing_fields(self):
        response = self.client.post(
            "/api/farms",
            json={"farm_name": "Incomplete Farm"}
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.get_json()["success"])

    def test_create_farm_success(self):
        response = self.create_farm()
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.get_json()["success"])
        self.assertEqual(
            response.get_json()["data"]["farm_name"],
            "Unittest Farm"
        )

    def test_create_farm_invalid_area(self):
        response = self.client.post(
            "/api/farms",
            json={
                "farm_name": "Invalid Farm",
                "owner_name": "Test Owner",
                "location": "Lingayen",
                "area_hectares": 0
            }
        )
        self.assertEqual(response.status_code, 400)

    # ==========================================
    # FARM PUT TESTS
    # ==========================================

    def test_update_farm_success(self):
        farm = self.create_farm().get_json()["data"]

        response = self.client.put(
            f"/api/farms/{farm['id']}",
            json={
                "farm_name": "Updated Farm",
                "owner_name": "Updated Owner",
                "location": "Dagupan",
                "area_hectares": 3.5
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["success"])
        self.assertEqual(
            response.get_json()["data"]["farm_name"],
            "Updated Farm"
        )

    def test_update_farm_invalid_area(self):
        farm = self.create_farm().get_json()["data"]

        response = self.client.put(
            f"/api/farms/{farm['id']}",
            json={
                "farm_name": "Updated Farm",
                "owner_name": "Updated Owner",
                "location": "Dagupan",
                "area_hectares": 0
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_update_nonexistent_farm(self):
        response = self.client.put(
            "/api/farms/99999",
            json={
                "farm_name": "Missing Farm",
                "owner_name": "Test Owner",
                "location": "Lingayen",
                "area_hectares": 2
            }
        )

        self.assertEqual(response.status_code, 404)

    # ==========================================
    # SEASON POST TESTS
    # ==========================================

    def test_create_season_success(self):
        farm_response = self.create_farm()
        farm_id = farm_response.get_json()["data"]["id"]

        response = self.create_season(farm_id)

        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.get_json()["success"])

    def test_create_season_invalid_type(self):
        farm_response = self.create_farm()
        farm_id = farm_response.get_json()["data"]["id"]

        response = self.client.post(
            "/api/seasons",
            json={
                "farm_id": farm_id,
                "season_type": "Summer Season",
                "crop_year": 2026,
                "planting_date": "2026-06-01",
                "harvest_date": "2026-10-15",
                "harvested_kg": 10000
            }
        )

        self.assertEqual(response.status_code, 400)

    # ==========================================
    # SEASON PUT TESTS
    # ==========================================

    def test_update_season_success(self):
        farm = self.create_farm().get_json()["data"]
        season = self.create_season(farm["id"]).get_json()["data"]

        response = self.client.put(
            f"/api/seasons/{season['id']}",
            json={
                "farm_id": farm["id"],
                "season_type": "Dry Season",
                "crop_year": 2027,
                "planting_date": "2027-01-01",
                "harvest_date": "2027-05-15",
                "harvested_kg": 12000,
                "notes": "Updated season"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["success"])
        self.assertEqual(
            response.get_json()["data"]["season_type"],
            "Dry Season"
        )

    def test_update_season_invalid_type(self):
        farm = self.create_farm().get_json()["data"]
        season = self.create_season(farm["id"]).get_json()["data"]

        response = self.client.put(
            f"/api/seasons/{season['id']}",
            json={
                "farm_id": farm["id"],
                "season_type": "Summer Season",
                "crop_year": 2027,
                "planting_date": "2027-01-01",
                "harvest_date": "2027-05-15",
                "harvested_kg": 12000
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_update_nonexistent_season(self):
        farm = self.create_farm().get_json()["data"]

        response = self.client.put(
            "/api/seasons/99999",
            json={
                "farm_id": farm["id"],
                "season_type": "Wet Season",
                "crop_year": 2027,
                "planting_date": "2027-06-01",
                "harvest_date": "2027-10-15",
                "harvested_kg": 10000
            }
        )

        self.assertEqual(response.status_code, 404)

    # ==========================================
    # INPUT COST POST TESTS
    # ==========================================

    def test_create_input_cost_success(self):
        farm = self.create_farm().get_json()["data"]
        season = self.create_season(farm["id"]).get_json()["data"]

        response = self.create_input_cost(season["id"])

        self.assertEqual(response.status_code, 201)

    def test_create_input_cost_negative_amount(self):
        response = self.client.post(
            "/api/input-costs",
            json={
                "season_id": 1,
                "category": "Seed",
                "amount": -100
            }
        )

        self.assertEqual(response.status_code, 400)

    # ==========================================
    # INPUT COST PUT TESTS
    # ==========================================

    def test_update_input_cost_success(self):
        farm = self.create_farm().get_json()["data"]
        season = self.create_season(farm["id"]).get_json()["data"]
        cost = self.create_input_cost(season["id"]).get_json()["data"]

        response = self.client.put(
            f"/api/input-costs/{cost['id']}",
            json={
                "season_id": season["id"],
                "category": "Fertilizer",
                "amount": 2500,
                "description": "Updated fertilizer expense"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["success"])
        self.assertEqual(
            response.get_json()["data"]["category"],
            "Fertilizer"
        )

    def test_update_input_cost_invalid_amount(self):
        farm = self.create_farm().get_json()["data"]
        season = self.create_season(farm["id"]).get_json()["data"]
        cost = self.create_input_cost(season["id"]).get_json()["data"]

        response = self.client.put(
            f"/api/input-costs/{cost['id']}",
            json={
                "season_id": season["id"],
                "category": "Seed",
                "amount": -100
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_update_nonexistent_input_cost(self):
        farm = self.create_farm().get_json()["data"]
        season = self.create_season(farm["id"]).get_json()["data"]

        response = self.client.put(
            "/api/input-costs/99999",
            json={
                "season_id": season["id"],
                "category": "Seed",
                "amount": 100
            }
        )

        self.assertEqual(response.status_code, 404)

    # ==========================================
    # WEATHER API TESTS
    # ==========================================

    @patch(
        "api.routes.get_historical_weather",
        return_value={
            "location": "Lingayen",
            "country": "Philippines",
            "days_recorded": 10,
            "average_temperature_c": 29.5,
            "total_precipitation_mm": 120.0,
            "daily": []
        }
    )
    def test_get_season_weather_success(self, mock_weather):
        farm = self.create_farm().get_json()["data"]
        season = self.create_season(farm["id"]).get_json()["data"]

        response = self.client.get(
            f"/api/weather/season/{season['id']}"
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.get_json()["success"])
        self.assertEqual(
            response.get_json()["data"]["location"],
            "Lingayen"
        )
        mock_weather.assert_called_once()

    def test_get_season_weather_nonexistent_season(self):
        response = self.client.get("/api/weather/season/99999")

        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.get_json()["success"])


    # ==========================================
    # DELETE TESTS
    # ==========================================

    def test_delete_nonexistent_input_cost(self):
        response = self.client.delete("/api/input-costs/99999")
        self.assertEqual(response.status_code, 404)

    def test_delete_input_cost_success(self):
        farm = self.create_farm().get_json()["data"]
        season = self.create_season(farm["id"]).get_json()["data"]
        cost = self.create_input_cost(season["id"]).get_json()["data"]

        response = self.client.delete(
            f"/api/input-costs/{cost['id']}"
        )

        self.assertEqual(response.status_code, 200)

    def test_delete_season_with_costs_returns_conflict(self):
        farm = self.create_farm().get_json()["data"]
        season = self.create_season(farm["id"]).get_json()["data"]

        self.create_input_cost(season["id"])

        response = self.client.delete(
            f"/api/seasons/{season['id']}"
        )

        self.assertEqual(response.status_code, 409)


if __name__ == "__main__":
    unittest.main()
