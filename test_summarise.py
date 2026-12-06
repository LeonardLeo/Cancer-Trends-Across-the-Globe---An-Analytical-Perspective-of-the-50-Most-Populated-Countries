import csv
import tempfile
import unittest
from pathlib import Path
from summarise import summarise, coverage_chart


class SummaryTests(unittest.TestCase):
    def test_record_counts_and_means(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.csv"
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(["Age_Group", "Cancer_Type", "Incidence", "Mortality", "Prevalence"])
                writer.writerows([["15-24", "A", 2, 1, 10],
                                  ["15-24", "A", 4, 3, 20],
                                  ["65+", "B", 8, 4, 30]])
            rows = summarise(path)
            self.assertEqual(sum(r["records"] for r in rows), 3)
            self.assertEqual(rows[0]["mean_recorded_incidence"], 3)
            self.assertEqual(rows[0]["mean_recorded_prevalence"], 15)
            self.assertIn("not numbers of patients", coverage_chart(rows))


if __name__ == "__main__":
    unittest.main()
