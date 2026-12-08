
from database.db import get_db_connection
from models.farm import Farm


def create_farm(farm_data):
    """Validate and save a new farm to the database."""

    farm = Farm(
        farm_name=farm_data["farm_name"],
        owner_name=farm_data["owner_name"],
        location=farm_data["location"],
        area_hectares=farm_data["area_hectares"]
    )

    farm.validate()

    connection = get_db_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO farms (
                farm_name,
                owner_name,
                location,
                area_hectares
            )
            VALUES (?, ?, ?, ?)
            RETURNING id
            """,
            (
                farm.farm_name,
                farm.owner_name,
                farm.location,
                farm.area_hectares
            )
        )

        farm.id = cursor.fetchone()['id']
        connection.commit()

        return farm.to_dict()

    finally:
        connection.close()


def get_all_farms():
    """Retrieve all registered farms."""

    connection = get_db_connection()

    try:
        rows = connection.execute(
            "SELECT * FROM farms ORDER BY id DESC"
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_farm_by_id(farm_id):
    """Retrieve a farm using its ID."""

    connection = get_db_connection()

    try:
        row = connection.execute(
            "SELECT * FROM farms WHERE id = ?",
            (farm_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()


def update_farm(farm_id, farm_data):
    """Validate and update an existing farm."""

    farm = Farm(
        farm_name=farm_data["farm_name"],
        owner_name=farm_data["owner_name"],
        location=farm_data["location"],
        area_hectares=farm_data["area_hectares"],
        farm_id=farm_id
    )

    farm.validate()

    connection = get_db_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE farms
            SET farm_name = ?,
                owner_name = ?,
                location = ?,
                area_hectares = ?
            WHERE id = ?
            """,
            (
                farm.farm_name,
                farm.owner_name,
                farm.location,
                farm.area_hectares,
                farm_id
            )
        )

        connection.commit()

        if cursor.rowcount == 0:
            return None

        return farm.to_dict()

    finally:
        connection.close()


def delete_farm(farm_id):
    """Delete a farm using its ID."""

    connection = get_db_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM farms WHERE id = ?",
            (farm_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
