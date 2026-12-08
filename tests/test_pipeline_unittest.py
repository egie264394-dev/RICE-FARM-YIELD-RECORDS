import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import pandas as pd

from pipeline.processor import RiceFarmPipeline


def sample_data():
    return pd.DataFrame([
        {
            "farm_id": 1,
            "farm_name": " Green Farm ",
            "owner_name": " Juan Dela Cruz ",
            "location": " Lingayen ",
            "area_hectares": 2.5,
            "season_id": 1,
            "season_type": " Wet Season ",
            "crop_year": 2026,
            "planting_date": "2026-06-01",
            "harvest_date": "2026-10-15",
            "harvested_kg": 10000
        },
        {
            "farm_id": 2,
            "farm_name": "Test Farm",
            "owner_name": "Pedro Santos",
            "location": "Dagupan",
            "area_hectares": 0,
            "season_id": 2,
            "season_type": "Dry Season",
            "crop_year": 2026,
            "planting_date": "2026-01-01",
            "harvest_date": "2026-04-30",
            "harvested_kg": 5000
        },
        {
            "farm_id": 3,
            "farm_name": "Another Farm",
            "owner_name": "Maria Santos",
            "location": "Lingayen",
            "area_hectares": 1.5,
            "season_id": 3,
            "season_type": "Dry Season",
            "crop_year": 2026,
            "planting_date": "2026-01-01",
            "harvest_date": "2026-04-30",
            "harvested_kg": 6000
        }
    ])


class TestRiceFarmPipeline(unittest.TestCase):

    def setUp(self):
        self.pipeline = RiceFarmPipeline()

    def test_acquire_returns_dataframe(self):
        mock_connection = MagicMock()
        mock_connection.execute.return_value.fetchall.return_value = [
            {
                "farm_id": 1,
                "farm_name": "Green Farm",
                "owner_name": "Juan",
                "location": "Lingayen",
                "area_hectares": 2.5,
                "season_id": 1,
                "season_type": "Wet Season",
                "crop_year": 2026,
                "planting_date": "2026-06-01",
                "harvest_date": "2026-10-15",
                "harvested_kg": 10000
            }
        ]

        with patch(
            "pipeline.processor.get_db_connection",
            return_value=mock_connection
        ):
            result = self.pipeline.acquire()

        self.assertIsInstance(result, pd.DataFrame)
        self.assertEqual(len(result), 1)
        self.assertEqual(self.pipeline.pipeline_log[0]["stage"], "Acquire")
        mock_connection.close.assert_called_once()

    def test_validate_before_acquire_raises_error(self):
        with self.assertRaises(ValueError):
            self.pipeline.validate()

    def test_validate_rejects_missing_columns(self):
        self.pipeline.raw_data = pd.DataFrame({
            "farm_id": [1],
            "farm_name": ["Green Farm"]
        })

        with self.assertRaises(ValueError):
            self.pipeline.validate()

    def test_validate_filters_invalid_records(self):
        self.pipeline.raw_data = sample_data()

        result = self.pipeline.validate()

        self.assertEqual(len(result), 2)
        self.assertTrue((result["area_hectares"] > 0).all())
        self.assertTrue((result["harvested_kg"] >= 0).all())

    def test_clean_removes_duplicates(self):
        data = sample_data().iloc[[0, 0]].copy()

        result = self.pipeline.clean(data)

        self.assertEqual(len(result), 1)

    def test_clean_removes_extra_whitespace(self):
        data = sample_data().iloc[[0]].copy()

        result = self.pipeline.clean(data)

        self.assertEqual(result.iloc[0]["farm_name"], "Green Farm")
        self.assertEqual(result.iloc[0]["owner_name"], "Juan Dela Cruz")
        self.assertEqual(result.iloc[0]["location"], "Lingayen")

    def test_process_calculates_yield(self):
        data = sample_data().iloc[[0]].copy()

        result = self.pipeline.process(data)

        self.assertAlmostEqual(
            result.iloc[0]["yield_per_hectare"],
            4000.00
        )

    def test_store_before_process_raises_error(self):
        with self.assertRaises(ValueError):
            self.pipeline.store()

    def test_store_creates_csv_file(self):
        data = sample_data().iloc[[0]].copy()
        self.pipeline.process(data)

        with tempfile.TemporaryDirectory() as temp_folder:
            with patch(
                "config.Config.EXPORT_FOLDER",
                temp_folder
            ):
                output_path = self.pipeline.store()

            self.assertTrue(os.path.exists(output_path))
            self.assertTrue(output_path.endswith(".csv"))

            exported = pd.read_csv(output_path)
            self.assertEqual(len(exported), 1)
            self.assertIn("yield_per_hectare", exported.columns)

    def test_pipeline_log_records_completed_stages(self):
        self.pipeline.raw_data = sample_data()

        self.pipeline.validate()
        self.pipeline.clean(self.pipeline.validate())
        self.pipeline.process(self.pipeline.cleaned_data)

        stages = [
            entry["stage"]
            for entry in self.pipeline.pipeline_log
        ]

        self.assertIn("Validate", stages)
        self.assertIn("Clean", stages)
        self.assertIn("Process", stages)


if __name__ == "__main__":
    unittest.main()
