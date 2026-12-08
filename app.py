
import base64
from io import BytesIO

import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from flask import Flask, render_template, request, redirect, url_for, flash, Response
from config import Config
from database.db import init_db, get_db_connection
from api.routes import api
from pipeline.processor import RiceFarmPipeline


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    init_db()
    app.register_blueprint(api)

    # DASHBOARD
    @app.route("/")
    def index():
        return render_template("index.html")

    # FARM RECORDS
    @app.route("/farms", methods=["GET", "POST"])
    def farms():
        if request.method == "POST":
            farm_name = request.form.get("farm_name", "").strip()
            owner_name = request.form.get("owner_name", "").strip()
            location = request.form.get("location", "").strip()
            area = request.form.get("area_hectares", "").strip()

            if not farm_name or not owner_name or not location or not area:
                flash("Please complete all fields.", "error")
                return redirect(url_for("farms"))

            try:
                area_hectares = float(area)
                if area_hectares <= 0:
                    raise ValueError
            except ValueError:
                flash("Farm area must be a number greater than zero.", "error")
                return redirect(url_for("farms"))

            connection = get_db_connection()
            connection.execute(
                """
                INSERT INTO farms
                (farm_name, owner_name, location, area_hectares)
                VALUES (?, ?, ?, ?)
                """,
                (farm_name, owner_name, location, area_hectares)
            )
            connection.commit()
            connection.close()

            flash("Farm record added successfully!", "success")
            return redirect(url_for("farms"))

        connection = get_db_connection()
        farm_records = connection.execute(
            "SELECT * FROM farms ORDER BY id DESC"
        ).fetchall()
        connection.close()

        return render_template("farms.html", farms=farm_records)

    # SEASON RECORDS
    @app.route("/seasons", methods=["GET", "POST"])
    def seasons():
        connection = get_db_connection()

        if request.method == "POST":
            farm_id = request.form.get("farm_id", "").strip()
            season_type = request.form.get("season_type", "").strip()
            crop_year = request.form.get("crop_year", "").strip()
            planting_date = request.form.get("planting_date", "").strip()
            harvest_date = request.form.get("harvest_date", "").strip()
            harvested_kg = request.form.get("harvested_kg", "").strip()

            try:
                farm_id = int(farm_id)
                crop_year = int(crop_year)
                harvested_kg = float(harvested_kg)

                if season_type not in ["Wet Season", "Dry Season"]:
                    raise ValueError

                if harvested_kg < 0:
                    raise ValueError

                farm_exists = connection.execute(
                    "SELECT id FROM farms WHERE id = ?",
                    (farm_id,)
                ).fetchone()

                if not farm_exists:
                    raise ValueError

                if not planting_date or not harvest_date:
                    raise ValueError

            except (ValueError, TypeError):
                connection.close()
                flash("Please enter valid season information.", "error")
                return redirect(url_for("seasons"))

            connection.execute(
                """
                INSERT INTO seasons
                (farm_id, season_type, crop_year, planting_date,
                 harvest_date, harvested_kg)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    farm_id,
                    season_type,
                    crop_year,
                    planting_date,
                    harvest_date,
                    harvested_kg
                )
            )
            connection.commit()
            connection.close()

            flash("Season record added successfully!", "success")
            return redirect(url_for("seasons"))

        farm_records = connection.execute(
            "SELECT * FROM farms ORDER BY farm_name"
        ).fetchall()

        season_records = connection.execute(
            """
            SELECT seasons.*, farms.farm_name
            FROM seasons
            JOIN farms ON seasons.farm_id = farms.id
            ORDER BY seasons.crop_year DESC
            """
        ).fetchall()

        connection.close()

        return render_template(
            "seasons.html",
            farms=farm_records,
            seasons=season_records
        )

    # DELETE FARM RECORD
    @app.route("/farms/delete/<int:farm_id>", methods=["POST"])
    def delete_farm(farm_id):
        connection = get_db_connection()
        connection.execute(
            "DELETE FROM farms WHERE id = ?", (farm_id,)
        )
        connection.commit()
        connection.close()

        flash("Farm record deleted.", "success")
        return redirect(url_for("farms"))

    # DELETE SEASON RECORD
    @app.route("/seasons/delete/<int:season_id>", methods=["POST"])
    def delete_season(season_id):
        connection = get_db_connection()

        existing_costs = connection.execute(
            "SELECT id FROM input_costs WHERE season_id = ?",
            (season_id,)
        ).fetchone()

        if existing_costs:
            connection.close()
            flash(
                "Cannot delete this season because it has input cost records. Delete those costs first.",
                "error"
            )
            return redirect(url_for("seasons"))

        result = connection.execute(
            "DELETE FROM seasons WHERE id = ?",
            (season_id,)
        )

        connection.commit()
        deleted = result.rowcount
        connection.close()

        if deleted:
            flash("Season record deleted successfully!", "success")
        else:
            flash("Season record not found.", "error")

        return redirect(url_for("seasons"))

    # INPUT COST RECORDS
    @app.route("/costs", methods=["GET", "POST"])
    def costs():
        connection = get_db_connection()

        if request.method == "POST":
            season_id = request.form.get("season_id", "").strip()
            category = request.form.get("category", "").strip()
            amount = request.form.get("amount", "").strip()
            description = request.form.get("description", "").strip()

            try:
                season_id = int(season_id)
                amount = float(amount)

                if amount < 0:
                    raise ValueError

                if category not in ["Seed", "Fertilizer", "Labor"]:
                    raise ValueError

                season_exists = connection.execute(
                    "SELECT id FROM seasons WHERE id = ?",
                    (season_id,)
                ).fetchone()

                if not season_exists:
                    raise ValueError

            except (ValueError, TypeError):
                connection.close()
                flash("Please enter valid input cost information.", "error")
                return redirect(url_for("costs"))

            connection.execute(
                """
                INSERT INTO input_costs
                (season_id, category, amount, description)
                VALUES (?, ?, ?, ?)
                """,
                (season_id, category, amount, description)
            )
            connection.commit()
            connection.close()

            flash("Input cost added successfully!", "success")
            return redirect(url_for("costs"))

        season_records = connection.execute(
            """
            SELECT seasons.id, seasons.season_type, seasons.crop_year,
                   farms.farm_name
            FROM seasons
            JOIN farms ON seasons.farm_id = farms.id
            ORDER BY seasons.crop_year DESC
            """
        ).fetchall()

        cost_records = connection.execute(
            """
            SELECT input_costs.*, seasons.season_type,
                   seasons.crop_year, farms.farm_name
            FROM input_costs
            JOIN seasons ON input_costs.season_id = seasons.id
            JOIN farms ON seasons.farm_id = farms.id
            ORDER BY input_costs.id DESC
            """
        ).fetchall()

        total_cost = connection.execute(
            "SELECT COALESCE(SUM(amount), 0) AS total FROM input_costs"
        ).fetchone()["total"]

        connection.close()

        return render_template(
            "costs.html",
            seasons=season_records,
            costs=cost_records,
            total_cost=total_cost
        )

    # DELETE INPUT COST
    @app.route("/costs/delete/<int:cost_id>", methods=["POST"])
    def delete_cost(cost_id):
        connection = get_db_connection()
        connection.execute(
            "DELETE FROM input_costs WHERE id = ?", (cost_id,)
        )
        connection.commit()
        connection.close()

        flash("Input cost deleted.", "success")
        return redirect(url_for("costs"))

    # YIELD PER HECTARE
    @app.route("/yield")
    def yield_records():
        connection = get_db_connection()

        yield_records = connection.execute(
            """
            SELECT
                seasons.id,
                seasons.season_type,
                seasons.crop_year,
                seasons.harvested_kg,
                farms.farm_name,
                farms.owner_name,
                farms.location,
                farms.area_hectares,
                CASE
                    WHEN farms.area_hectares > 0
                    THEN seasons.harvested_kg / farms.area_hectares
                    ELSE 0
                END AS yield_per_hectare
            FROM seasons
            JOIN farms ON seasons.farm_id = farms.id
            ORDER BY seasons.crop_year DESC
            """
        ).fetchall()

        connection.close()

        return render_template(
            "yield.html",
            records=yield_records
        )

    # SEASON COMPARISON ANALYTICS
    @app.route("/analytics")
    def analytics():
        connection = get_db_connection()

        rows = connection.execute(
            """
            SELECT
                farms.farm_name,
                seasons.season_type,
                seasons.crop_year,
                seasons.harvested_kg,
                farms.area_hectares,
                seasons.harvested_kg / farms.area_hectares
                    AS yield_per_hectare
            FROM seasons
            JOIN farms ON seasons.farm_id = farms.id
            WHERE farms.area_hectares > 0
            ORDER BY seasons.crop_year, seasons.id
            """
        ).fetchall()

        connection.close()

        chart_image = None
        records = []

        if rows:
            records = [dict(row) for row in rows]
            df = pd.DataFrame(records)

            df["season_label"] = (
                df["farm_name"] + " - " +
                df["season_type"] + " " +
                df["crop_year"].astype(str)
            )

            figure, axis = plt.subplots(figsize=(10, 5))

            axis.bar(
                df["season_label"],
                df["yield_per_hectare"]
            )

            axis.set_title("Rice Farm Season Yield Comparison")
            axis.set_xlabel("Farm and Season")
            axis.set_ylabel("Yield (kg per hectare)")
            axis.tick_params(axis="x", rotation=25)

            figure.tight_layout()

            image_buffer = BytesIO()
            figure.savefig(image_buffer, format="png")
            image_buffer.seek(0)

            chart_image = base64.b64encode(
                image_buffer.getvalue()
            ).decode("utf-8")

            plt.close(figure)

        return render_template(
            "analytics.html",
            records=records,
            chart_image=chart_image
        )

    # HISTORICAL SEASON WEATHER
    @app.route("/weather")
    def weather_page():
        return render_template("weather.html")

    # CSV EXPORT
    @app.route("/export/csv")
    def export_csv():
        connection = get_db_connection()

        try:
            rows = connection.execute(
                """
                SELECT
                    farms.farm_name,
                    farms.owner_name,
                    farms.location,
                    farms.area_hectares,
                    seasons.season_type,
                    seasons.crop_year,
                    seasons.planting_date,
                    seasons.harvest_date,
                    seasons.harvested_kg
                FROM seasons
                JOIN farms ON seasons.farm_id = farms.id
                WHERE farms.area_hectares > 0
                ORDER BY seasons.crop_year DESC
                """
            ).fetchall()
        finally:
            connection.close()

        columns = [
            "farm_name",
            "owner_name",
            "location",
            "area_hectares",
            "season_type",
            "crop_year",
            "planting_date",
            "harvest_date",
            "harvested_kg"
        ]

        df = pd.DataFrame(
            [dict(row) for row in rows],
            columns=columns
        )

        df["yield_per_hectare"] = [
            round(float(harvested) / float(area), 2)
            for harvested, area in zip(
                df["harvested_kg"],
                df["area_hectares"]
            )
        ]

        csv_data = df.to_csv(index=False)

        return Response(
            csv_data,
            mimetype="text/csv",
            headers={
                "Content-Disposition":
                    "attachment; filename=rice_farm_season_records.csv"
            }
        )

    # DATA PROCESSING PIPELINE
    @app.route("/pipeline")
    def pipeline_page():
        result = RiceFarmPipeline().run()

        return render_template(
            "pipeline.html",
            records=result["data"].to_dict(orient="records"),
            pipeline_log=result["log"],
            output_filename="pipeline_yield_results.csv"
        )

    @app.route("/pipeline/export")
    def pipeline_export():
        import os
        from flask import send_file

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

        RiceFarmPipeline().run()

        return send_file(
            output_path,
            mimetype="text/csv",
            as_attachment=True,
            download_name="pipeline_yield_results.csv"
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)
