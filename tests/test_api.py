
import importlib

import pytest

from config import Config


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a separate temporary database for every test.
    test_database = tmp_path / "test_rice_farm.db"
    monkeypatch.setattr(Config, "DATABASE", str(test_database))

    # Reload the application after changing the database path.
    import app as app_module
    app_module = importlib.reload(app_module)

    test_app = app_module.create_app()
    test_app.config["TESTING"] = True

    with test_app.test_client() as test_client:
        yield test_client


def test_api_home(client):
    response = client.get("/api/")

    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_get_farms(client):
    response = client.get("/api/farms")

    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_get_seasons(client):
    response = client.get("/api/seasons")

    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_get_input_costs(client):
    response = client.get("/api/input-costs")

    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_get_yield(client):
    response = client.get("/api/yield")

    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_get_analytics(client):
    response = client.get("/api/analytics")

    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_get_nonexistent_farm(client):
    response = client.get("/api/farms/99999")

    assert response.status_code == 404
    assert response.get_json()["success"] is False


def test_create_farm_missing_fields(client):
    response = client.post(
        "/api/farms",
        json={"farm_name": "Test Farm"}
    )

    assert response.status_code == 400
    assert response.get_json()["success"] is False


def test_create_farm_success(client):
    response = client.post(
        "/api/farms",
        json={
            "farm_name": "API Test Farm",
            "owner_name": "Juan Dela Cruz",
            "location": "Lingayen, Pangasinan",
            "area_hectares": 2.5
        }
    )

    assert response.status_code == 201
    assert response.get_json()["success"] is True
    assert response.get_json()["data"]["farm_name"] == "API Test Farm"


def test_delete_input_cost_success(client):
    # Create a farm.
    farm_response = client.post(
        "/api/farms",
        json={
            "farm_name": "Delete Test Farm",
            "owner_name": "Test Owner",
            "location": "Lingayen, Pangasinan",
            "area_hectares": 2.5
        }
    )

    assert farm_response.status_code == 201
    farm_id = farm_response.get_json()["data"]["id"]

    # Create a season.
    season_response = client.post(
        "/api/seasons",
        json={
            "farm_id": farm_id,
            "season_type": "Wet Season",
            "crop_year": 2026,
            "planting_date": "2026-06-01",
            "harvest_date": "2026-10-15",
            "harvested_kg": 10000,
            "notes": "API delete test"
        }
    )

    assert season_response.status_code == 201
    season_id = season_response.get_json()["data"]["id"]

    # Create an input cost.
    cost_response = client.post(
        "/api/input-costs",
        json={
            "season_id": season_id,
            "category": "Seed",
            "amount": 100,
            "description": "Temporary API delete test"
        }
    )

    assert cost_response.status_code == 201

    # Get the created input cost ID.
    costs_response = client.get("/api/input-costs")

    assert costs_response.status_code == 200

    costs = costs_response.get_json()["data"]
    assert len(costs) == 1

    cost_id = costs[0]["id"]

    # Delete the input cost.
    delete_response = client.delete(
        f"/api/input-costs/{cost_id}"
    )

    assert delete_response.status_code == 200
    assert delete_response.get_json()["success"] is True

    # Verify that the input cost was deleted.
    final_response = client.get("/api/input-costs")

    assert final_response.status_code == 200
    assert final_response.get_json()["data"] == []
