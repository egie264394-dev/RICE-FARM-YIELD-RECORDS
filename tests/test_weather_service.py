import unittest
from datetime import date, timedelta
from unittest.mock import Mock, patch

import requests

from services import weather_service


class TestWeatherService(unittest.TestCase):

    def setUp(self):
        weather_service._weather_cache.clear()

        self.start_date = (date.today() - timedelta(days=10)).isoformat()
        self.end_date = (date.today() - timedelta(days=9)).isoformat()

    def make_response(self, data):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = data
        return response

    def mock_api_responses(self):
        geocoding = self.make_response({
            "results": [{
                "latitude": 16.02,
                "longitude": 120.23,
                "name": "Lingayen",
                "country": "Philippines"
            }]
        })

        archive = self.make_response({
            "daily": {
                "time": [self.start_date, self.end_date],
                "temperature_2m_mean": [28.5, 29.0],
                "precipitation_sum": [12.5, 8.0]
            }
        })

        return geocoding, archive

    def test_get_historical_weather_success(self):
        responses = self.mock_api_responses()

        with patch.object(
            weather_service.requests,
            "get",
            side_effect=responses
        ):
            result = weather_service.get_historical_weather(
                "Lingayen, Pangasinan",
                self.start_date,
                self.end_date
            )

        self.assertEqual(result["location"], "Lingayen")
        self.assertEqual(result["days_recorded"], 2)
        self.assertEqual(result["average_temperature_c"], 28.75)
        self.assertEqual(result["total_precipitation_mm"], 20.5)
        self.assertEqual(len(result["daily"]), 2)

    def test_weather_results_are_cached(self):
        responses = self.mock_api_responses()

        with patch.object(
            weather_service.requests,
            "get",
            side_effect=responses
        ) as mock_get:
            first = weather_service.get_historical_weather(
                "Lingayen, Pangasinan",
                self.start_date,
                self.end_date
            )

            second = weather_service.get_historical_weather(
                "Lingayen, Pangasinan",
                self.start_date,
                self.end_date
            )

        self.assertEqual(first, second)
        self.assertEqual(mock_get.call_count, 2)

    def test_invalid_date_format(self):
        with self.assertRaises(weather_service.WeatherServiceError):
            weather_service.get_historical_weather(
                "Lingayen",
                "invalid-date",
                self.end_date
            )

    def test_start_date_after_end_date(self):
        with self.assertRaises(weather_service.WeatherServiceError):
            weather_service.get_historical_weather(
                "Lingayen",
                self.end_date,
                self.start_date
            )

    def test_recent_date_is_rejected(self):
        recent_date = (date.today() - timedelta(days=2)).isoformat()

        with self.assertRaises(weather_service.WeatherServiceError):
            weather_service.get_historical_weather(
                "Lingayen",
                recent_date,
                recent_date
            )

    def test_geocoding_timeout(self):
        with patch.object(
            weather_service.requests,
            "get",
            side_effect=requests.Timeout
        ):
            with self.assertRaises(weather_service.WeatherServiceError):
                weather_service.get_historical_weather(
                    "Lingayen",
                    self.start_date,
                    self.end_date
                )

    def test_location_not_found(self):
        response = self.make_response({"results": []})

        with patch.object(
            weather_service.requests,
            "get",
            return_value=response
        ):
            with self.assertRaises(weather_service.WeatherServiceError):
                weather_service.get_historical_weather(
                    "Unknown Location",
                    self.start_date,
                    self.end_date
                )


if __name__ == "__main__":
    unittest.main()
