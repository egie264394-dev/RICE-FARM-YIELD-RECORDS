
import sqlite3

from config import Config
from models.farm import Farm
from models.season import Season
from models.input_cost import InputCost


TARGET_RECORDS = 20

SAMPLE_FARMS = [
    ("Sample Rice Farm 01", "Juan Dela Cruz", "Lingayen, Pangasinan", 2.5),
    ("Sample Rice Farm 02", "Pedro Santos", "Binmaley, Pangasinan", 3.0),
    ("Sample Rice Farm 03", "Maria Reyes", "Dagupan City, Pangasinan", 1.8),
    ("Sample Rice Farm 04", "Jose Garcia", "Mangaldan, Pangasinan", 4.0),
    ("Sample Rice Farm 05", "Ana Mendoza", "Calasiao, Pangasinan", 2.2),
    ("Sample Rice Farm 06", "Carlos Ramos", "San Fabian, Pangasinan", 3.5),
    ("Sample Rice Farm 07", "Rosa Torres", "Binmaley, Pangasinan", 2.0),
    ("Sample Rice Farm 08", "Miguel Flores", "Lingayen, Pangasinan", 5.0),
    ("Sample Rice Farm 09", "Elena Cruz", "Sta. Barbara, Pangasinan", 2.7),
    ("Sample Rice Farm 10", "Ramon Diaz", "Mangaldan, Pangasinan", 3.2),
    ("Sample Rice Farm 11", "Liza Aquino", "Calasiao, Pangasinan", 1.5),
    ("Sample Rice Farm 12", "Daniel Bautista", "Dagupan City, Pangasinan", 4.5),
    ("Sample Rice Farm 13", "Teresa Villanueva", "Lingayen, Pangasinan", 2.8),
    ("Sample Rice Farm 14", "Andres Castillo", "Binmaley, Pangasinan", 3.8),
    ("Sample Rice Farm 15", "Gloria Navarro", "San Fabian, Pangasinan", 2.4),
    ("Sample Rice Farm 16", "Roberto Perez", "Mangaldan, Pangasinan", 4.2),
    ("Sample Rice Farm 17", "Carmen Lopez", "Calasiao, Pangasinan", 1.9),
    ("Sample Rice Farm 18", "Fernando Lim", "Sta. Barbara, Pangasinan", 3.1),
    ("Sample Rice Farm 19", "Beatriz Ramos", "Lingayen, Pangasinan", 2.6),
]

SEASON_TYPES = ["Wet Season", "Dry Season"]

COST_CATEGORIES = ["Seed", "Fertilizer", "Labor"]


def get_count(connection, table):
    return connection.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]


def seed_database():
    connection = sqlite3.connect(Config.DATABASE)
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        connection.execute("BEGIN")

        # 1. SEED FARMS
        farm_count = get_count(connection, "farms")
        added_farms = 0

        for farm_data in SAMPLE_FARMS:
            if farm_count >= TARGET_RECORDS:
                break

            farm = Farm(*farm_data)
            farm.validate()

            existing = connection.execute(
                "SELECT id FROM farms WHERE farm_name = ?",
                (farm.farm_name,)
            ).fetchone()

            if existing:
                continue

            connection.execute(
                """
                INSERT INTO farms
                (farm_name, owner_name, location, area_hectares)
                VALUES (?, ?, ?, ?)
                """,
                (
                    farm.farm_name,
                    farm.owner_name,
                    farm.location,
                    farm.area_hectares
                )
            )

            farm_count += 1
            added_farms += 1

        # 2. SEED SEASONS
        season_count = get_count(connection, "seasons")
        added_seasons = 0

        farm_ids = [
            row[0] for row in connection.execute(
                "SELECT id FROM farms ORDER BY id"
            ).fetchall()
        ]

        season_number = 1

        while season_count < TARGET_RECORDS:
            farm_id = farm_ids[(season_number - 1) % len(farm_ids)]
            season_type = SEASON_TYPES[(season_number - 1) % 2]

            season = Season(
                farm_id=farm_id,
                season_type=season_type,
                crop_year=2026,
                planting_date="2026-01-15",
                harvest_date="2026-05-15",
                harvested_kg=5000 + (season_number * 250),
                notes="Sample data for academic testing"
            )

            season.validate()

            connection.execute(
                """
                INSERT INTO seasons
                (
                    farm_id, season_type, crop_year,
                    planting_date, harvest_date,
                    harvested_kg, notes
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    season.farm_id,
                    season.season_type,
                    season.crop_year,
                    season.planting_date,
                    season.harvest_date,
                    season.harvested_kg,
                    season.notes
                )
            )

            season_count += 1
            added_seasons += 1
            season_number += 1

        # 3. SEED INPUT COSTS
        cost_count = get_count(connection, "input_costs")
        added_costs = 0

        season_ids = [
            row[0] for row in connection.execute(
                "SELECT id FROM seasons ORDER BY id"
            ).fetchall()
        ]

        cost_number = 1

        while cost_count < TARGET_RECORDS:
            season_id = season_ids[
                (cost_number - 1) % len(season_ids)
            ]

            category = COST_CATEGORIES[
                (cost_number - 1) % len(COST_CATEGORIES)
            ]

            cost = InputCost(
                season_id=season_id,
                category=category,
                amount=1500 + (cost_number * 250),
                description="Sample farming input expense"
            )

            cost.validate()

            connection.execute(
                """
                INSERT INTO input_costs
                (season_id, category, amount, description)
                VALUES (?, ?, ?, ?)
                """,
                (
                    cost.season_id,
                    cost.category,
                    cost.amount,
                    cost.description
                )
            )

            cost_count += 1
            added_costs += 1
            cost_number += 1

        connection.commit()

        print("\nDATABASE SEEDING COMPLETED")
        print("--------------------------")
        print(f"New farms added: {added_farms}")
        print(f"New seasons added: {added_seasons}")
        print(f"New input costs added: {added_costs}")
        print("\nFINAL RECORD COUNTS")
        print(f"Farms: {get_count(connection, 'farms')}")
        print(f"Seasons: {get_count(connection, 'seasons')}")
        print(f"Input Costs: {get_count(connection, 'input_costs')}")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    seed_database()
