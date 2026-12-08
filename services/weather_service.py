import time
from datetime import date, timedelta

import requests


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"

REQUEST_TIMEOUT = 10
CACHE_TTL = 3600

_weather_cache = {}


class WeatherServiceError(Exception):
    """Raised when weather data cannot be retrieved."""


def get_coordinates(location):
    """Convert a farm location into latitude and longitude."""

    if not location or not location.strip():
        raise WeatherServiceError("Farm location is required.")

    original_location = location.strip()

    normalized_location = (
        original_location
        .replace("Sta.", "Santa")
        .replace("sta.", "Santa")
        .replace("Sto.", "Santo")
        .replace("sto.", "Santo")
    )

    # Search the municipality separately from its province.
    municipality = normalized_location.split(",")[0].strip()

    search_names = list(dict.fromkeys([
        municipality,
        normalized_location,
        original_location
    ]))

    try:
        for search_name in search_names:
            response = requests.get(
                GEOCODING_URL,
                params={
                    "name": search_name,
                    "count": 10,
                    "language": "en",
                    "format": "json",
                    "countryCode": "PH"
                },
                timeout=REQUEST_TIMEOUT
            )
            response.raise_for_status()
            data = response.json()

            results = data.get("results", [])

            if results:
                if "pangasinan" in original_location.lower():
                    matching = [
                        item for item in results
                        if (
                            not item.get("admin2")
                            or "pangasinan" in str(
                                item.get("admin2", "")
                            ).lower()
                        )
                    ]

                    if matching:
                        results = matching
                    else:
                        continue

                selected = results[0]

                return {
                    "latitude": selected["latitude"],
                    "longitude": selected["longitude"],
                    "location": selected.get("name", original_location),
                    "country": selected.get("country", "")
                }

    except requests.RequestException as exc:
        raise WeatherServiceError(
            "Weather location service is temporarily unavailable."
        ) from exc

    except ValueError as exc:
        raise WeatherServiceError(
            "Invalid response from weather location service."
        ) from exc

    raise WeatherServiceError(
        f"No coordinates found for location: {original_location}"
    )


def get_historical_weather(location, start_date, end_date):
    """
    Retrieve daily temperature and precipitation for a farm season.

    Results are cached for one hour to reduce repeated API requests.
    """

    try:
        start = date.fromisoformat(str(start_date))
        end = date.fromisoformat(str(end_date))
    except (TypeError, ValueError) as exc:
        raise WeatherServiceError(
            "Dates must use YYYY-MM-DD format."
        ) from exc

    if start > end:
        raise WeatherServiceError(
            "Start date must not be later than end date."
        )

    if end > date.today() - timedelta(days=5):
        raise WeatherServiceError(
            "Historical weather data is available only for dates "
            "at least five days in the past."
        )

    cache_key = (
        location.strip().lower(),
        start.isoformat(),
        end.isoformat()
    )

    cached = _weather_cache.get(cache_key)

    if cached and time.time() - cached["timestamp"] < CACHE_TTL:
        return cached["data"]

    coordinates = get_coordinates(location)

    try:
        response = requests.get(
            ARCHIVE_URL,
            params={
                "latitude": coordinates["latitude"],
                "longitude": coordinates["longitude"],
                "start_date": start.isoformat(),
                "end_date": end.isoformat(),
                "daily": [
                    "temperature_2m_mean",
                    "precipitation_sum"
                ],
                "timezone": "Asia/Manila"
            },
            timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()

    except requests.RequestException as exc:
        raise WeatherServiceError(
            "Historical weather service is temporarily unavailable."
        ) from exc

    except ValueError as exc:
        raise WeatherServiceError(
            "Invalid response from historical weather service."
        ) from exc

    daily = data.get("daily")

    if not daily:
        raise WeatherServiceError(
            "No historical weather data is available for this period."
        )

    temperatures = daily.get("temperature_2m_mean") or []
    precipitation = daily.get("precipitation_sum") or []
    dates = daily.get("time") or []

    if not dates or len(dates) != len(temperatures) or len(dates) != len(precipitation):
        raise WeatherServiceError(
            "Historical weather response is incomplete."
        )

    valid_temperatures = [
        value for value in temperatures if value is not None
    ]
    valid_precipitation = [
        value for value in precipitation if value is not None
    ]

    result = {
        "location": coordinates["location"],
        "country": coordinates["country"],
        "latitude": coordinates["latitude"],
        "longitude": coordinates["longitude"],
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "days_recorded": len(dates),
        "average_temperature_c": (
            round(sum(valid_temperatures) / len(valid_temperatures), 2)
            if valid_temperatures else None
        ),
        "total_precipitation_mm": (
            round(sum(valid_precipitation), 2)
            if valid_precipitation else None
        ),
        "daily": [
            {
                "date": dates[index],
                "temperature_c": temperatures[index],
                "precipitation_mm": precipitation[index]
            }
            for index in range(len(dates))
        ],
        "source": "Open-Meteo Historical Weather API"
    }

    _weather_cache[cache_key] = {
        "timestamp": time.time(),
        "data": result
    }

    return result
