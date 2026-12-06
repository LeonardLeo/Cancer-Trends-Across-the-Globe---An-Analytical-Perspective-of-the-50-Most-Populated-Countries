import csv
import tempfile
import unittest
from pathlib import Path
from associations import analyse, correlation_chart, OUTCOMES, FACTORS


class AssociationTests(unittest.TestCase):
    def test_known_correlation_and_group_counts(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=["Risk_Factors", *OUTCOMES, *FACTORS])
                writer.writeheader()
                for i in range(1, 5):
                    row = {name: i for name in OUTCOMES + FACTORS}
                    row["Mortality"] = 5-i
                    row["Obesity_%"] = 2
                    row["Risk_Factors"] = "A" if i < 3 else "B"
                    writer.writerow(row)
            report = analyse(path)
            r = {(x["factor"],x["outcome"]):x["pearson_r"] for x in report["relationships"]}
            self.assertEqual(r[("Tobacco_Use_%","Incidence")], 1)
            self.assertEqual(r[("Tobacco_Use_%","Mortality")], -1)
            self.assertIsNone(r[("Obesity_%","Incidence")])
            self.assertEqual(sum(x["records"] for x in report["risk_label_summaries"]),4)
            self.assertIn("Correlation does not establish causation", correlation_chart(report))


if __name__ == "__main__":
    unittest.main()
