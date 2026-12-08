
from database.db import get_db_connection
from models.input_cost import InputCost


def create_input_cost(cost_data):
    """Validate and save a new input cost."""

    cost = InputCost(
        season_id=cost_data["season_id"],
        category=cost_data["category"],
        amount=cost_data["amount"],
        description=cost_data.get("description")
    )

    cost.validate()

    connection = get_db_connection()

    try:
        season = connection.execute(
            "SELECT id FROM seasons WHERE id = ?",
            (cost.season_id,)
        ).fetchone()

        if not season:
            raise ValueError("The selected season does not exist.")

        cursor = connection.execute(
            """
            INSERT INTO input_costs (
                season_id,
                category,
                amount,
                description
            )
            VALUES (?, ?, ?, ?)
            RETURNING id
            """,
            (
                cost.season_id,
                cost.category,
                cost.amount,
                cost.description
            )
        )

        cost.id = cursor.fetchone()['id']
        connection.commit()

        return cost.to_dict()

    finally:
        connection.close()


def get_all_input_costs():
    """Retrieve all input cost records."""

    connection = get_db_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                input_costs.*,
                seasons.season_type,
                seasons.crop_year,
                farms.farm_name
            FROM input_costs
            JOIN seasons ON input_costs.season_id = seasons.id
            JOIN farms ON seasons.farm_id = farms.id
            ORDER BY input_costs.id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_costs_by_season(season_id):
    """Retrieve input costs for a specific season."""

    connection = get_db_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM input_costs
            WHERE season_id = ?
            ORDER BY id DESC
            """,
            (season_id,)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def update_input_cost(cost_id, cost_data):
    """Validate and update an existing input cost."""

    cost = InputCost(
        season_id=cost_data["season_id"],
        category=cost_data["category"],
        amount=cost_data["amount"],
        description=cost_data.get("description"),
        cost_id=cost_id
    )

    cost.validate()

    connection = get_db_connection()

    try:
        season = connection.execute(
            "SELECT id FROM seasons WHERE id = ?",
            (cost.season_id,)
        ).fetchone()

        if not season:
            raise ValueError("The selected season does not exist.")

        cursor = connection.execute(
            """
            UPDATE input_costs
            SET season_id = ?,
                category = ?,
                amount = ?,
                description = ?
            WHERE id = ?
            """,
            (
                cost.season_id,
                cost.category,
                cost.amount,
                cost.description,
                cost_id
            )
        )

        connection.commit()

        if cursor.rowcount == 0:
            return None

        cost.id = cost_id
        return cost.to_dict()

    finally:
        connection.close()


def delete_input_cost(cost_id):
    """Delete an input cost record."""

    connection = get_db_connection()

    try:
        cursor = connection.execute(
            "DELETE FROM input_costs WHERE id = ?",
            (cost_id,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
