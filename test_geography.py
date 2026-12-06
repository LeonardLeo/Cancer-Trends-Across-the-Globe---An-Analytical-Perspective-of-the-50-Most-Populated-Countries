import tempfile
import unittest
from pathlib import Path

from geography import check


class GeographyTests(unittest.TestCase):
    def test_exact_joins_and_range_checks(self):
        with tempfile.TemporaryDirectory() as folder:
            c = Path(folder) / "continents.csv"
            g = Path(folder) / "coordinates.csv"
            c.write_text("name,Continent\nAlpha,AS\nBeta,EU\nBeta,EU\n,AF\n")
            g.write_text("name,longitude,latitude\nAlpha,30,120\nBeta,30,20\nBeta,30,20\n")
            result = check(["Alpha", "Beta", "Gamma"], c, g)
            self.assertEqual(result["continent_missing"], ["Gamma"])
            self.assertEqual(result["continent_ambiguous"], ["Beta"])
            self.assertEqual(result["coordinates_missing"], ["Gamma"])
            self.assertEqual(result["coordinates_ambiguous"], ["Beta"])
            self.assertEqual(result["latitude_outside_range"], ["Alpha"])
            self.assertEqual(result["blank_lookup_labels"]["continents"], 1)
            self.assertEqual(result["country_labels_by_continent_code"], {"AS": 1})


if __name__ == "__main__":
    unittest.main()
