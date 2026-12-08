
import importlib
import sqlite3

import pytest

from config import Config


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a separate temporary database for every test
    test_database = tmp_path / "test_rice_farm.db"
    monkeypatch.setattr(Config, "DATABASE", str(test_database))

    # Import/reload the application after changing the database path
    import app as app_module
    app_module = importlib.reload(app_module)

    test_app = app_module.create_app()
    test_app.config["TESTING"] = True

    with test_app.test_client() as test_client:
        yield test_client


def add_sample_farm(client):
    return client.post(
        "/farms",
        data={
            "farm_name": "Test Rice Farm",
            "owner_name": "Test Owner",
            "location": "Lingayen, Pangasinan",
            "area_hectares": "2.5",
        },
        follow_redirects=True,
    )


def add_sample_season(client):
    add_sample_farm(client)

    return client.post(
        "/seasons",
        data={
            "farm_id": "1",
            "season_type": "Wet Season",
            "crop_year": "2026",
            "planting_date": "2026-06-01",
            "harvest_date": "2026-10-15",
            "harvested_kg": "10000",
        },
        follow_redirects=True,
    )


def test_dashboard_loads(client):
    response = client.get("/")
    assert response.status_code == 200


def test_farm_page_loads(client):
    response = client.get("/farms")
    assert response.status_code == 200


def test_add_farm(client):
    response = add_sample_farm(client)

    assert response.status_code == 200
    assert b"Test Rice Farm" in response.data


def test_add_season(client):
    response = add_sample_season(client)

    assert response.status_code == 200
    assert b"Wet Season" in response.data


def test_add_input_cost(client):
    add_sample_season(client)

    response = client.post(
        "/costs",
        data={
            "season_id": "1",
            "category": "Seed",
            "amount": "5000",
            "description": "Test seed expense",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Test seed expense" in response.data


def test_yield_page_loads(client):
    add_sample_season(client)

    response = client.get("/yield")

    assert response.status_code == 200
    assert b"4000" in response.data


def test_analytics_page_loads(client):
    add_sample_season(client)

    response = client.get("/analytics")

    assert response.status_code == 200
    assert b"Season Comparison Analytics" in response.data
    assert b"data:image/png;base64," in response.data
    assert b"Test Rice Farm" in response.data

def test_csv_export(client):
    add_sample_season(client)

    response = client.get("/export/csv")

    assert response.status_code == 200
    assert response.mimetype == "text/csv"
    assert b"farm_name" in response.data
    assert b"Test Rice Farm" in response.data


def test_season_cannot_be_deleted_with_input_costs(client):
    add_sample_season(client)

    client.post(
        "/costs",
        data={
            "season_id": "1",
            "category": "Seed",
            "amount": "5000",
            "description": "Test expense",
        },
    )

    response = client.post(
        "/seasons/delete/1",
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Cannot delete this season" in response.data

    # Verify that the season still exists
    connection = sqlite3.connect(Config.DATABASE)
    season = connection.execute(
        "SELECT id FROM seasons WHERE id = 1"
    ).fetchone()
    connection.close()

    assert season is not None


def test_pipeline_page_loads(client, tmp_path, monkeypatch):
    monkeypatch.setattr(
        Config,
        "EXPORT_FOLDER",
        str(tmp_path / "exports")
    )

    add_sample_season(client)

    response = client.get("/pipeline")

    assert response.status_code == 200
    assert b"Rice Farm Data Processing Pipeline" in response.data
    assert b"Acquire" in response.data
    assert b"Validate" in response.data
    assert b"Clean" in response.data
    assert b"Process" in response.data
    assert b"Store" in response.data
    assert b"Serve / Visualize" in response.data
    assert b"4000" in response.data


def test_pipeline_export(client, tmp_path, monkeypatch):
    monkeypatch.setattr(
        Config,
        "EXPORT_FOLDER",
        str(tmp_path / "exports")
    )

    add_sample_season(client)

    response = client.get("/pipeline/export")

    assert response.status_code == 200
    assert response.mimetype == "text/csv"
    assert b"attachment" in response.headers["Content-Disposition"].encode()
    assert b"Test Rice Farm" in response.data
    assert b"yield_per_hectare" in response.data
