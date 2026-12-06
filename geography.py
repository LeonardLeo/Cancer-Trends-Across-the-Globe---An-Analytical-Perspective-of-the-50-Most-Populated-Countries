"""Check whether the two supplied geographical lookups can safely join to the data."""
import argparse
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from audit import git_blob

EXPECTED = {
    "countries and continents.csv": "2b95ebe5b7e283bdca5020533c1e1ca954902069",
    "Countries Longitude and Latitude.csv": "da861403c221412004b258270d4f3645410f371b",
}


def lookup(path):
    rows = defaultdict(list)
    blank = 0
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            name = row["name"].strip()
            if not name:
                blank += 1
            else:
                rows[name].append(row)
    return rows, blank


def check(countries, continent_path, coordinates_path):
    continents, blank_continents = lookup(continent_path)
    coordinates, blank_coordinates = lookup(coordinates_path)
    country_names = sorted(set(countries))
    report = {
        "country_count": len(country_names),
        "source_hashes": {Path(p).name: git_blob(p) for p in (continent_path, coordinates_path)},
        "blank_lookup_labels": {"continents": blank_continents, "coordinates": blank_coordinates},
        "continent_missing": [],
        "continent_ambiguous": [],
        "coordinates_missing": [],
        "coordinates_ambiguous": [],
        "latitude_outside_range": [],
        "longitude_outside_range": [],
        "invalid_coordinate_values": [],
        "country_labels_by_continent_code": {},
    }
    counts = Counter()
    for name in country_names:
        matches = continents.get(name, [])
        if not matches or (len(matches) == 1 and not matches[0]["Continent"].strip()):
            report["continent_missing"].append(name)
        elif len(matches) > 1:
            report["continent_ambiguous"].append(name)
        else:
            counts[matches[0]["Continent"]] += 1
        matches = coordinates.get(name, [])
        if not matches:
            report["coordinates_missing"].append(name)
            continue
        if len(matches) != 1:
            report["coordinates_ambiguous"].append(name)
            continue
        try:
            lat = float(matches[0]["latitude"])
            lon = float(matches[0]["longitude"])
            if not all(math.isfinite(x) for x in (lat, lon)):
                raise ValueError
        except (ValueError, TypeError):
            report["invalid_coordinate_values"].append(name)
            continue
        if not -90 <= lat <= 90:
            report["latitude_outside_range"].append(name)
        if not -180 <= lon <= 180:
            report["longitude_outside_range"].append(name)
    report["country_labels_by_continent_code"] = dict(counts)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, default=Path("results/data_audit.json"))
    parser.add_argument("--output", type=Path, default=Path("results/geography_audit.json"))
    args = parser.parse_args()
    original = json.loads(args.audit.read_text(encoding="utf-8"))
    report = check(original["label_counts"]["Country"], "countries and continents.csv",
                   "Countries Longitude and Latitude.csv")
    if report["source_hashes"] != EXPECTED:
        raise SystemExit("Original lookup file integrity check failed")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
