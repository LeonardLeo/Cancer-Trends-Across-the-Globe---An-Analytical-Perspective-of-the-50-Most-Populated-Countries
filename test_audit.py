import csv
import tempfile
import unittest
from pathlib import Path

from audit import EXPECTED, audit, git_blob


class AuditTests(unittest.TestCase):
    def test_repeated_labels_are_not_exact_duplicates(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.csv"
            row = ["Example", "15-24", "Lung", "Obesity"] + ["1"] * (len(EXPECTED) - 4)
            changed = row.copy()
            changed[EXPECTED.index("Life_Expectancy")] = "2"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(EXPECTED)
                writer.writerows([row, row, changed])
            report = audit(path)
            self.assertEqual(report["rows"], 3)
            self.assertEqual(report["exact_duplicate_rows"], 1)
            self.assertEqual(report["repeated_label_combinations"], 1)
            self.assertEqual(report["countries_with_multiple_life_expectancy_values"], 1)
            self.assertEqual(report["source_git_blob"], git_blob(path))

    def test_invalid_number(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(EXPECTED)
                writer.writerow(["Example", "15-24", "Lung", "Obesity", "nan"] + ["1"] * (len(EXPECTED) - 5))
            self.assertEqual(audit(path)["invalid"], {"Incidence": 1})

    def test_bad_header(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.csv"
            path.write_text("country,year\nExample,2020\n")
            with self.assertRaises(ValueError):
                audit(path)


if __name__ == "__main__":
    unittest.main()
