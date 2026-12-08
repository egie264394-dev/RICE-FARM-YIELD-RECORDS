
import pandas as pd

from database.db import get_db_connection


def get_season_analytics():
    """Retrieve and process rice farm season analytics."""

    connection = get_db_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                farms.farm_name,
                seasons.season_type,
                seasons.crop_year,
                seasons.harvested_kg,
                farms.area_hectares
            FROM seasons
            JOIN farms ON seasons.farm_id = farms.id
            WHERE farms.area_hectares > 0
            ORDER BY seasons.crop_year ASC
            """
        ).fetchall()

        records = [dict(row) for row in rows]

    finally:
        connection.close()

    if not records:
        return pd.DataFrame()

    df = pd.DataFrame(records)

    df["yield_per_hectare"] = (
        df["harvested_kg"] / df["area_hectares"]
    ).round(2)

    df["season_label"] = (
        df["farm_name"]
        + " - "
        + df["season_type"]
        + " "
        + df["crop_year"].astype(str)
    )

    return df


def get_average_yield_by_season():
    """Calculate average yield for each season type."""

    df = get_season_analytics()

    if df.empty:
        return []

    summary = (
        df.groupby("season_type")["yield_per_hectare"]
        .mean()
        .round(2)
        .reset_index()
    )

    return summary.to_dict(orient="records")
