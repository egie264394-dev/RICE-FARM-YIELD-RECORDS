
class Farm:
    """Represents a registered rice farm."""

    def __init__(
        self,
        farm_name,
        owner_name,
        location,
        area_hectares,
        farm_id=None
    ):
        self.id = farm_id
        self.farm_name = farm_name
        self.owner_name = owner_name
        self.location = location
        self.area_hectares = float(area_hectares)

    def validate(self):
        """Check whether the farm information is valid."""

        if not self.farm_name.strip():
            raise ValueError("Farm name is required.")

        if not self.owner_name.strip():
            raise ValueError("Owner name is required.")

        if not self.location.strip():
            raise ValueError("Farm location is required.")

        if self.area_hectares <= 0:
            raise ValueError("Farm area must be greater than zero.")

        return True

    def to_dict(self):
        """Convert farm information into a dictionary."""

        return {
            "id": self.id,
            "farm_name": self.farm_name,
            "owner_name": self.owner_name,
            "location": self.location,
            "area_hectares": self.area_hectares
        }
