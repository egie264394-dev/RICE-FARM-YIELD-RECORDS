
from flask import Blueprint, jsonify, request

from services.farm_service import (
    create_farm,
    get_all_farms,
    get_farm_by_id,
    update_farm,
    delete_farm
)

from services.season_service import (
    create_season,
    get_all_seasons,
    get_season_by_id,
    update_season,
    delete_season
)

from services.input_cost_service import (
    create_input_cost,
    get_all_input_costs,
    get_costs_by_season,
    update_input_cost,
    delete_input_cost
)

from database.db import get_db_connection
from services.weather_service import (
    get_historical_weather,
    WeatherServiceError
)

from services.yield_service import get_all_yield_records

from services.analytics_service import (
    get_season_analytics,
    get_average_yield_by_season
)


api = Blueprint("api", __name__, url_prefix="/api")


def error_response(message, status_code):
    return jsonify({
        "success": False,
        "message": message,
        "error": message
    }), status_code


def validate_json(required_fields):
    """Check whether the request contains a valid JSON object."""

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return None, error_response(
            "A valid JSON object is required.",
            400
        )

    missing = [
        field for field in required_fields
        if field not in data
    ]

    if missing:
        return None, error_response(
            "Missing fields: " + ", ".join(missing),
            400
        )

    return data, None


# ==========================================
# API HOME
# ==========================================

@api.route("/", methods=["GET"])
def api_home():
    return jsonify({
        "success": True,
        "message": "Rice Farm Yield Records API",
        "endpoints": [
            "/api/farms",
            "/api/farms/<farm_id>",
            "/api/seasons",
            "/api/seasons/<season_id>",
            "/api/input-costs",
            "/api/input-costs/<cost_id>",
            "/api/seasons/<season_id>/input-costs",
            "/api/yield",
            "/api/analytics",
            "/api/weather/season/<season_id>"
        ]
    }), 200


# ==========================================
# FARM API
# ==========================================

@api.route("/farms", methods=["GET"])
def api_get_farms():
    return jsonify({
        "success": True,
        "data": get_all_farms()
    }), 200


@api.route("/farms/<int:farm_id>", methods=["GET"])
def api_get_farm(farm_id):
    farm = get_farm_by_id(farm_id)

    if not farm:
        return error_response("Farm not found.", 404)

    return jsonify({
        "success": True,
        "data": farm
    }), 200


@api.route("/farms", methods=["POST"])
def api_create_farm():
    data, error = validate_json([
        "farm_name",
        "owner_name",
        "location",
        "area_hectares"
    ])

    if error:
        return error

    try:
        farm = create_farm(data)

        return jsonify({
            "success": True,
            "message": "Farm created successfully.",
            "data": farm
        }), 201

    except (ValueError, TypeError) as error:
        return error_response(str(error), 400)


@api.route("/farms/<int:farm_id>", methods=["PUT"])
def api_update_farm(farm_id):
    if not get_farm_by_id(farm_id):
        return error_response("Farm not found.", 404)

    data, error = validate_json([
        "farm_name",
        "owner_name",
        "location",
        "area_hectares"
    ])

    if error:
        return error

    try:
        farm = update_farm(farm_id, data)

        if not farm:
            return error_response("Farm not found.", 404)

        return jsonify({
            "success": True,
            "message": "Farm updated successfully.",
            "data": farm
        }), 200

    except (ValueError, TypeError) as error:
        return error_response(str(error), 400)


@api.route("/farms/<int:farm_id>", methods=["DELETE"])
def api_delete_farm(farm_id):
    farm = get_farm_by_id(farm_id)

    if not farm:
        return error_response("Farm not found.", 404)

    try:
        if not delete_farm(farm_id):
            return error_response("Unable to delete farm.", 500)

        return jsonify({
            "success": True,
            "message": "Farm deleted successfully."
        }), 200

    except Exception:
        return error_response(
            "An error occurred while deleting the farm.",
            500
        )


# ==========================================
# SEASON API
# ==========================================

@api.route("/seasons", methods=["GET"])
def api_get_seasons():
    return jsonify({
        "success": True,
        "data": get_all_seasons()
    }), 200


@api.route("/seasons/<int:season_id>", methods=["GET"])
def api_get_season(season_id):
    season = get_season_by_id(season_id)

    if not season:
        return error_response("Season not found.", 404)

    return jsonify({
        "success": True,
        "data": season
    }), 200


@api.route("/seasons", methods=["POST"])
def api_create_season():
    data, error = validate_json([
        "farm_id",
        "season_type",
        "crop_year",
        "planting_date",
        "harvest_date"
    ])

    if error:
        return error

    try:
        season = create_season(data)

        return jsonify({
            "success": True,
            "message": "Season created successfully.",
            "data": season
        }), 201

    except (ValueError, TypeError) as error:
        return error_response(str(error), 400)


@api.route("/seasons/<int:season_id>", methods=["PUT"])
def api_update_season(season_id):
    if not get_season_by_id(season_id):
        return error_response("Season not found.", 404)

    data, error = validate_json([
        "farm_id",
        "season_type",
        "crop_year",
        "planting_date",
        "harvest_date"
    ])

    if error:
        return error

    try:
        season = update_season(season_id, data)

        if not season:
            return error_response("Season not found.", 404)

        return jsonify({
            "success": True,
            "message": "Season updated successfully.",
            "data": season
        }), 200

    except (ValueError, TypeError) as error:
        return error_response(str(error), 400)


@api.route("/seasons/<int:season_id>", methods=["DELETE"])
def api_delete_season(season_id):
    season = get_season_by_id(season_id)

    if not season:
        return error_response("Season not found.", 404)

    if get_costs_by_season(season_id):
        return error_response(
            "This season has input cost records. Delete those costs first.",
            409
        )

    try:
        deleted = delete_season(season_id)

        if not deleted:
            return error_response("Unable to delete season.", 500)

        return jsonify({
            "success": True,
            "message": "Season deleted successfully."
        }), 200

    except Exception:
        return error_response(
            "An error occurred while deleting the season.",
            500
        )


# ==========================================
# INPUT COST API
# ==========================================

@api.route("/input-costs", methods=["GET"])
def api_get_input_costs():
    return jsonify({
        "success": True,
        "data": get_all_input_costs()
    }), 200


@api.route("/input-costs", methods=["POST"])
def api_create_input_cost():
    data, error = validate_json([
        "season_id",
        "category",
        "amount"
    ])

    if error:
        return error

    try:
        cost = create_input_cost(data)

        return jsonify({
            "success": True,
            "message": "Input cost created successfully.",
            "data": cost
        }), 201

    except (ValueError, TypeError) as error:
        return error_response(str(error), 400)


@api.route("/input-costs/<int:cost_id>", methods=["PUT"])
def api_update_input_cost(cost_id):
    data, error = validate_json([
        "season_id",
        "category",
        "amount"
    ])

    if error:
        return error

    try:
        cost = update_input_cost(cost_id, data)

        if not cost:
            return error_response("Input cost not found.", 404)

        return jsonify({
            "success": True,
            "message": "Input cost updated successfully.",
            "data": cost
        }), 200

    except (ValueError, TypeError) as error:
        return error_response(str(error), 400)


@api.route("/input-costs/<int:cost_id>", methods=["DELETE"])
def api_delete_input_cost(cost_id):
    try:
        deleted = delete_input_cost(cost_id)

        if not deleted:
            return error_response("Input cost not found.", 404)

        return jsonify({
            "success": True,
            "message": "Input cost deleted successfully."
        }), 200

    except Exception:
        return error_response(
            "An error occurred while deleting the input cost.",
            500
        )


@api.route("/seasons/<int:season_id>/input-costs", methods=["GET"])
def api_get_season_costs(season_id):
    if not get_season_by_id(season_id):
        return error_response("Season not found.", 404)

    return jsonify({
        "success": True,
        "data": get_costs_by_season(season_id)
    }), 200


# ==========================================
# ==========================================
# WEATHER API
# ==========================================

@api.route("/weather/season/<int:season_id>", methods=["GET"])
def api_get_season_weather(season_id):
    connection = get_db_connection()

    try:
        season = connection.execute(
            """
            SELECT
                farms.location,
                seasons.planting_date,
                seasons.harvest_date
            FROM seasons
            JOIN farms ON seasons.farm_id = farms.id
            WHERE seasons.id = ?
            """,
            (season_id,)
        ).fetchone()
    finally:
        connection.close()

    if not season:
        return error_response("Season not found.", 404)

    try:
        weather = get_historical_weather(
            season["location"],
            season["planting_date"],
            season["harvest_date"]
        )

        return jsonify({
            "success": True,
            "data": weather
        }), 200

    except WeatherServiceError as error:
        return error_response(str(error), 503)


# YIELD API
# ==========================================

@api.route("/yield", methods=["GET"])
def api_get_yield():
    return jsonify({
        "success": True,
        "data": get_all_yield_records()
    }), 200


# ==========================================
# ANALYTICS API
# ==========================================

@api.route("/analytics", methods=["GET"])
def api_get_analytics():
    df = get_season_analytics()

    records = (
        df.to_dict(orient="records")
        if not df.empty
        else []
    )

    return jsonify({
        "success": True,
        "data": records,
        "average_yield": get_average_yield_by_season()
    }), 200
