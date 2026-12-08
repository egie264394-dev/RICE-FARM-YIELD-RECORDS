import os
import time

import pandas as pd

from database.db import get_db_connection


class RiceFarmPipeline:
    """Processes rice farm records through defined data stages."""

    def __init__(self):
        self.raw_data = None
        self.cleaned_data = None
        self.processed_data = None
        self.pipeline_log = []

    def _log_stage(
        self,
        stage,
        records_in,
        records_out,
        errors,
        started,
        status="Completed"
    ):
        """Record execution metrics for a pipeline stage."""

        runtime = round(time.perf_counter() - started, 6)

        self.pipeline_log.append({
            "stage": stage,
            "records": records_out,
            "records_in": records_in,
            "records_out": records_out,
            "errors": errors,
            "runtime": runtime,
            "runtime_seconds": runtime,
            "status": status
        })

    def acquire(self):
        """Stage 1: Retrieve farm and season records."""

        started = time.perf_counter()
        connection = get_db_connection()

        try:
            rows = connection.execute(
                """
                SELECT
                    farms.id AS farm_id,
                    farms.farm_name,
                    farms.owner_name,
                    farms.location,
                    farms.area_hectares,
                    seasons.id AS season_id,
                    seasons.season_type,
                    seasons.crop_year,
                    seasons.planting_date,
                    seasons.harvest_date,
                    seasons.harvested_kg
                FROM farms
                INNER JOIN seasons
                    ON farms.id = seasons.farm_id
                ORDER BY seasons.crop_year ASC
                """
            ).fetchall()

            self.raw_data = pd.DataFrame(
                [dict(row) for row in rows]
            )

        except Exception:
            self._log_stage(
                "Acquire", 0, 0, 1, started, "Failed"
            )
            raise

        finally:
            connection.close()

        count = len(self.raw_data)

        self._log_stage(
            "Acquire", 0, count, 0, started
        )

        return self.raw_data

    def validate(self):
        """Stage 2: Check required values and valid numeric data."""

        started = time.perf_counter()

        if self.raw_data is None:
            raise ValueError("Run acquire() before validate().")

        records_in = len(self.raw_data)

        required_columns = [
            "farm_id",
            "farm_name",
            "area_hectares",
            "season_id",
            "season_type",
            "crop_year",
            "harvested_kg"
        ]

        missing_columns = [
            column for column in required_columns
            if column not in self.raw_data.columns
        ]

        if missing_columns:
            self._log_stage(
                "Validate",
                records_in,
                0,
                records_in or 1,
                started,
                "Failed"
            )
            raise ValueError(
                f"Missing required columns: {missing_columns}"
            )

        valid = self.raw_data.dropna(
            subset=required_columns
        ).copy()

        valid = valid[
            (valid["area_hectares"] > 0)
            & (valid["harvested_kg"] >= 0)
            & (valid["crop_year"] > 0)
        ]

        records_out = len(valid)

        self._log_stage(
            "Validate",
            records_in,
            records_out,
            records_in - records_out,
            started
        )

        return valid

    def clean(self, validated_data):
        """Stage 3: Normalize text and remove duplicate records."""

        started = time.perf_counter()
        records_in = len(validated_data)

        cleaned = validated_data.copy()

        text_columns = [
            "farm_name",
            "owner_name",
            "location",
            "season_type"
        ]

        for column in text_columns:
            if column in cleaned.columns:
                cleaned[column] = (
                    cleaned[column]
                    .astype(str)
                    .str.strip()
                )

        cleaned = cleaned.drop_duplicates(
            subset=["farm_id", "season_id"]
        )

        self.cleaned_data = cleaned.reset_index(drop=True)

        records_out = len(self.cleaned_data)

        self._log_stage(
            "Clean",
            records_in,
            records_out,
            records_in - records_out,
            started
        )

        return self.cleaned_data

    def process(self, cleaned_data):
        """Stage 4: Calculate yield per hectare."""

        started = time.perf_counter()
        records_in = len(cleaned_data)

        processed = cleaned_data.copy()

        processed["yield_per_hectare"] = (
            processed["harvested_kg"]
            / processed["area_hectares"]
        ).round(2)

        self.processed_data = processed

        records_out = len(processed)

        self._log_stage(
            "Process",
            records_in,
            records_out,
            0,
            started
        )

        return processed

    def store(self):
        """Stage 5: Store processed results as a CSV file."""

        started = time.perf_counter()

        if self.processed_data is None:
            raise ValueError("Run process() before store().")

        from config import Config

        export_folder = (
            "/tmp"
            if os.environ.get("VERCEL")
            else Config.EXPORT_FOLDER
        )

        os.makedirs(export_folder, exist_ok=True)

        output_path = os.path.join(
            export_folder,
            "pipeline_yield_results.csv"
        )

        try:
            self.processed_data.to_csv(
                output_path,
                index=False
            )
        except Exception:
            self._log_stage(
                "Store",
                len(self.processed_data),
                0,
                1,
                started,
                "Failed"
            )
            raise

        count = len(self.processed_data)

        self._log_stage(
            "Store", count, count, 0, started
        )

        return output_path

    def run(self):
        """Execute all data processing stages."""

        self.pipeline_log = []

        self.acquire()
        validated = self.validate()
        cleaned = self.clean(validated)
        self.process(cleaned)
        output_path = self.store()

        started = time.perf_counter()
        count = len(self.processed_data)

        self._log_stage(
            "Serve / Visualize",
            count,
            count,
            0,
            started,
            "Ready"
        )

        return {
            "data": self.processed_data,
            "log": self.pipeline_log,
            "output_path": output_path
        }
