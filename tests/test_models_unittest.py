import unittest

from models.farm import Farm
from models.season import Season
from models.input_cost import InputCost


class TestFarmModel(unittest.TestCase):

    def test_valid_farm(self):
        farm = Farm("Green Farm", "Juan Dela Cruz", "Lingayen", 2.5)
        self.assertTrue(farm.validate())

    def test_farm_to_dict(self):
        farm = Farm("Green Farm", "Juan Dela Cruz", "Lingayen", 2.5, 1)
        data = farm.to_dict()

        self.assertEqual(data["id"], 1)
        self.assertEqual(data["farm_name"], "Green Farm")
        self.assertEqual(data["area_hectares"], 2.5)

    def test_empty_farm_name(self):
        farm = Farm("", "Juan", "Lingayen", 2.5)
        with self.assertRaises(ValueError):
            farm.validate()

    def test_empty_owner_name(self):
        farm = Farm("Green Farm", "", "Lingayen", 2.5)
        with self.assertRaises(ValueError):
            farm.validate()

    def test_empty_location(self):
        farm = Farm("Green Farm", "Juan", "", 2.5)
        with self.assertRaises(ValueError):
            farm.validate()

    def test_zero_area_boundary(self):
        farm = Farm("Green Farm", "Juan", "Lingayen", 0)
        with self.assertRaises(ValueError):
            farm.validate()

    def test_negative_area(self):
        farm = Farm("Green Farm", "Juan", "Lingayen", -1)
        with self.assertRaises(ValueError):
            farm.validate()


class TestSeasonModel(unittest.TestCase):

    def test_valid_season(self):
        season = Season(
            1, "Wet Season", 2026,
            "2026-06-01", "2026-10-15", 10000
        )
        self.assertTrue(season.validate())

    def test_season_to_dict(self):
        season = Season(
            1, "Dry Season", 2026,
            "2026-01-01", "2026-04-30", 8000,
            "Sample notes", 2
        )
        data = season.to_dict()

        self.assertEqual(data["id"], 2)
        self.assertEqual(data["farm_id"], 1)
        self.assertEqual(data["season_type"], "Dry Season")
        self.assertEqual(data["harvested_kg"], 8000.0)

    def test_invalid_farm_id(self):
        season = Season(
            0, "Wet Season", 2026,
            "2026-06-01", "2026-10-15"
        )
        with self.assertRaises(ValueError):
            season.validate()

    def test_invalid_season_type(self):
        season = Season(
            1, "Summer Season", 2026,
            "2026-06-01", "2026-10-15"
        )
        with self.assertRaises(ValueError):
            season.validate()

    def test_invalid_crop_year(self):
        season = Season(
            1, "Wet Season", 0,
            "2026-06-01", "2026-10-15"
        )
        with self.assertRaises(ValueError):
            season.validate()

    def test_missing_planting_date(self):
        season = Season(
            1, "Wet Season", 2026,
            "", "2026-10-15"
        )
        with self.assertRaises(ValueError):
            season.validate()

    def test_missing_harvest_date(self):
        season = Season(
            1, "Wet Season", 2026,
            "2026-06-01", ""
        )
        with self.assertRaises(ValueError):
            season.validate()

    def test_negative_harvested_kg(self):
        season = Season(
            1, "Wet Season", 2026,
            "2026-06-01", "2026-10-15", -1
        )
        with self.assertRaises(ValueError):
            season.validate()

    def test_zero_harvested_kg_boundary(self):
        season = Season(
            1, "Wet Season", 2026,
            "2026-06-01", "2026-10-15", 0
        )
        self.assertTrue(season.validate())


class TestInputCostModel(unittest.TestCase):

    def test_valid_input_cost(self):
        cost = InputCost(1, "Seed", 1500)
        self.assertTrue(cost.validate())

    def test_input_cost_to_dict(self):
        cost = InputCost(1, "Fertilizer", 2500, "Rice fertilizer", 3)
        data = cost.to_dict()

        self.assertEqual(data["id"], 3)
        self.assertEqual(data["season_id"], 1)
        self.assertEqual(data["category"], "Fertilizer")
        self.assertEqual(data["amount"], 2500.0)

    def test_invalid_season_id(self):
        cost = InputCost(0, "Seed", 1500)
        with self.assertRaises(ValueError):
            cost.validate()

    def test_invalid_category(self):
        cost = InputCost(1, "Equipment", 1500)
        with self.assertRaises(ValueError):
            cost.validate()

    def test_negative_amount(self):
        cost = InputCost(1, "Labor", -100)
        with self.assertRaises(ValueError):
            cost.validate()

    def test_zero_amount_boundary(self):
        cost = InputCost(1, "Labor", 0)
        self.assertTrue(cost.validate())


if __name__ == "__main__":
    unittest.main()
