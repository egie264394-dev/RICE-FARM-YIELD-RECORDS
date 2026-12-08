
from database.db import get_db_connection
from models.season import Season


def create_season(season_data):
    """Validate and save a new season."""

    season = Season(
        farm_id=season_data["farm_id"],
        season_type=season_data["season_type"],
        crop_year=season_data["crop_year"],
        planting_date=season_data["planting_date"],
        harvest_date=season_data["harvest_date"],
        harvested_kg=season_data.get("harvested_kg", 0),
        notes=season_data.get("notes")
    )

    season.validate()

    connection = get_db_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO seasons (
                farm_id,
                season_type,
                crop_year,
                planting_date,
                harvest_date,
                harvested_kg,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            RETURNING id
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

        season.id = cursor.fetchone()['id']
        connection.commit()

        return season.to_dict()

    finally:
        connection.close()


def get_all_seasons():
    """Retrieve all seasons with their farm information."""

    connection = get_db_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                seasons.*,
                farms.farm_name
            FROM seasons
            JOIN farms ON seasons.farm_id = farms.id
            ORDER BY seasons.crop_year DESC, seasons.id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_season_by_id(season_id):
    """Retrieve one season by ID."""

    connection = get_db_connection()

    try:
        row = connection.execute(
            "SELECT * FROM seasons WHERE id = ?",
            (season_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()


def update_season(season_id, season_data):
    """Validate and update an existing season."""

    season = Season(
        farm_id=season_data["farm_id"],
        season_type=season_data["season_type"],
        crop_year=season_data["crop_year"],
        planting_date=season_data["planting_date"],
        harvest_date=season_data["harvest_date"],
        harvested_kg=season_data.get("harvested_kg", 0),
        notes=season_data.get("notes"),
        season_id=season_id
    )

    season.validate()

    connection = get_db_connection()

    try:
        farm = connection.execute(
            "SELECT id FROM farms WHERE id = ?",
            (season.farm_id,)
        ).fetchone()

        if not farm:
            raise ValueError("The selected farm does not exist.")

        cursor = connection.execute(
            """
            UPDATE seasons
            SET farm_id = ?,
                season_type = ?,
                crop_year = ?,
                planting_date = ?,
                harvest_date = ?,
                harvested_kg = ?,
                notes = ?
            WHERE id = ?
            """,
            (
                season.farm_id,
                season.season_type,
                season.crop_year,
                season.planting_date,
                season.harvest_date,
                season.harvested_kg,
                season.notes,
                season_id
            )
        )

        connection.commit()

        if cursor.rowcount == 0:
            return None

        season.id = season_id
        return season.to_dict()

    finally:
        connection.close()


def delete_season(season_id):
    """Delete a season if it has no associated input costs."""

    connection = get_db_connection()

    try:
        cost = connection.execute(
            "SELECT id FROM input_costs WHERE season_id = ?",
            (season_id,)
        ).fetchone()

        if cost:
            return False

        cursor = connection.execute(
            "DELETE FROM seasons WHERE id = ?",
            (season_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
