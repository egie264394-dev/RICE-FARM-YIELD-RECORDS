
class Season:
    """Represents a rice farming season."""

    VALID_SEASONS = ["Wet Season", "Dry Season"]

    def __init__(
        self,
        farm_id,
        season_type,
        crop_year,
        planting_date,
        harvest_date,
        harvested_kg=0,
        notes=None,
        season_id=None
    ):
        self.id = season_id
        self.farm_id = int(farm_id)
        self.season_type = season_type
        self.crop_year = int(crop_year)
        self.planting_date = planting_date
        self.harvest_date = harvest_date
        self.harvested_kg = float(harvested_kg)
        self.notes = notes

    def validate(self):
        """Validate the season information."""

        if self.farm_id <= 0:
            raise ValueError("A valid farm ID is required.")

        if self.season_type not in self.VALID_SEASONS:
            raise ValueError("Invalid season type.")

        if self.crop_year <= 0:
            raise ValueError("Crop year must be greater than zero.")

        if not self.planting_date:
            raise ValueError("Planting date is required.")

        if not self.harvest_date:
            raise ValueError("Harvest date is required.")

        if self.harvested_kg < 0:
            raise ValueError("Harvested kilograms cannot be negative.")

        return True

    def to_dict(self):
        """Convert season information into a dictionary."""

        return {
            "id": self.id,
            "farm_id": self.farm_id,
            "season_type": self.season_type,
            "crop_year": self.crop_year,
            "planting_date": self.planting_date,
            "harvest_date": self.harvest_date,
            "harvested_kg": self.harvested_kg,
            "notes": self.notes
        }
