from database.db import get_db_connection


def calculate_yield(harvested_kg, area_hectares):
    """Calculate rice yield per hectare."""

    harvested_kg = float(harvested_kg)
    area_hectares = float(area_hectares)

    if area_hectares <= 0:
        raise ValueError("Farm area must be greater than zero.")

    if harvested_kg < 0:
        raise ValueError("Harvested kilograms cannot be negative.")

    return round(harvested_kg / area_hectares, 2)


def get_all_yield_records():
    """Retrieve season records with calculated yield per hectare."""

    connection = get_db_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                seasons.id AS season_id,
                farms.farm_name,
                farms.owner_name,
                farms.area_hectares,
                seasons.season_type,
                seasons.crop_year,
                seasons.harvested_kg
            FROM seasons
            JOIN farms ON seasons.farm_id = farms.id
            WHERE farms.area_hectares > 0
            ORDER BY seasons.crop_year DESC
            """
        ).fetchall()

        records = []

        for row in rows:
            record = dict(row)
            record["yield_per_hectare"] = calculate_yield(
                record["harvested_kg"],
                record["area_hectares"]
            )
            records.append(record)

        return records

    finally:
        connection.close()
