
class InputCost:
    """Represents an expense recorded for a rice farming season."""

    VALID_CATEGORIES = ["Seed", "Fertilizer", "Labor"]

    def __init__(
        self,
        season_id,
        category,
        amount,
        description=None,
        cost_id=None
    ):
        self.id = cost_id
        self.season_id = int(season_id)
        self.category = category
        self.amount = float(amount)
        self.description = description

    def validate(self):
        """Validate the input cost information."""

        if self.season_id <= 0:
            raise ValueError("A valid season ID is required.")

        if self.category not in self.VALID_CATEGORIES:
            raise ValueError("Invalid input cost category.")

        if self.amount < 0:
            raise ValueError("Amount cannot be negative.")

        return True

    def to_dict(self):
        """Convert input cost information into a dictionary."""

        return {
            "id": self.id,
            "season_id": self.season_id,
            "category": self.category,
            "amount": self.amount,
            "description": self.description
        }
