"""Audit the original cancer dataset without treating its values as official statistics."""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

SOURCE_BLOB = "55d3c9bbd9f881b49672b4554628a63e5f941e8c"
LABELS = ("Country", "Age_Group", "Cancer_Type", "Risk_Factors")
MEASURES = ("Incidence", "Mortality", "Prevalence")
EXPECTED = LABELS + MEASURES + (
    "Urban_Population", "Health_Expenditure_%GDP", "Tobacco_Use_%",
    "Alcohol_Consumption_Liters", "Physical_Activity_%", "Obesity_%",
    "Air_Quality_Index", "UV_Radiation", "Family_History_%",
    "Genetic_Mutation_%", "Treatment_Coverage_%", "GDP_per_Capita",
    "Life_Expectancy", "Health_Infrastructure_Index", "Education_Index",
    "Population_Density",
)


def git_blob(path):
    """Hash exact file bytes in chunks, using Git's blob header."""
    path = Path(path)
    digest = hashlib.sha1(f"blob {path.stat().st_size}\0".encode())
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def audit(path):
    """Inspect every row, preserving the source rather than imputing or aggregating it."""
    counts = {field: Counter() for field in LABELS}
    missing, invalid, warnings = Counter(), Counter(), Counter()
    ranges = {}
    keys = Counter()
    country_values = defaultdict(lambda: {"life": set(), "gdp": set()})
    seen = set()
    duplicates = 0
    total = 0
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != EXPECTED:
            raise ValueError(f"Unexpected columns: {reader.fieldnames}")
        for row in reader:
            total += 1
            if None in row or any(value is None for value in row.values()):
                invalid["malformed_row"] += 1
                continue
            signature = hashlib.sha256(json.dumps(list(row.values()), ensure_ascii=False).encode()).digest()
            if signature in seen:
                duplicates += 1
            seen.add(signature)
            for field in EXPECTED:
                if not row[field].strip():
                    missing[field] += 1
            for field in LABELS:
                if row[field].strip():
                    counts[field][row[field].strip()] += 1
            keys[tuple(row[field] for field in LABELS)] += 1
            for field in EXPECTED[len(LABELS):]:
                try:
                    value = float(row[field])
                    if not math.isfinite(value):
                        raise ValueError
                except ValueError:
                    invalid[field] += 1
                    continue
                if field not in ranges:
                    ranges[field] = [value, value]
                else:
                    low, high = ranges[field]
                    ranges[field] = [min(low, value), max(high, value)]
                if field in MEASURES and value < 0:
                    warnings[f"negative_{field}"] += 1
                if field.endswith("%") and not 0 <= value <= 100:
                    warnings[f"outside_percentage_range_{field}"] += 1
                if field == "Life_Expectancy":
                    country_values[row["Country"]]["life"].add(value)
                if field == "GDP_per_Capita":
                    country_values[row["Country"]]["gdp"].add(value)
    return {
        "source_git_blob": git_blob(path),
        "rows": total,
        "columns": list(EXPECTED),
        "country_count": len(counts["Country"]),
        "label_counts": {field: dict(counter.most_common()) for field, counter in counts.items()},
        "missing": dict(missing),
        "invalid": dict(invalid),
        "warnings": dict(warnings),
        "exact_duplicate_rows": duplicates,
        "distinct_label_combinations": len(keys),
        "repeated_label_combinations": sum(value > 1 for value in keys.values()),
        "max_rows_per_label_combination": max(keys.values(), default=0),
        "countries_with_multiple_life_expectancy_values": sum(len(v["life"]) > 1 for v in country_values.values()),
        "countries_with_multiple_gdp_per_capita_values": sum(len(v["gdp"]) > 1 for v in country_values.values()),
        "numeric_ranges": ranges,
        "interpretation_limits": [
            "No year or observation date is present in the file.",
            "The source, population denominator and units of the outcome fields are not established.",
            "Repeated label combinations are not assumed to be duplicate observations.",
            "Country-level fields may vary between rows. Do not treat rows as independent national measurements.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("global_cancer_predictions.csv"))
    parser.add_argument("--output", type=Path, default=Path("results/data_audit.json"))
    parser.add_argument("--expect-original", action="store_true")
    args = parser.parse_args()
    report = audit(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if args.expect_original and report["source_git_blob"] != SOURCE_BLOB:
        raise SystemExit("Original dataset hash mismatch")
    if report["invalid"] or report["rows"] == 0:
        raise SystemExit("Dataset has malformed or non-numeric values; inspect the report.")


if __name__ == "__main__":
    main()
