"""Describe which groups are represented in the supplied data, not national cancer rates."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

MEASURES = ("Incidence", "Mortality", "Prevalence")


def summarise(path):
    cells = defaultdict(lambda: [0, 0.0, 0.0, 0.0])
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            cell = cells[(row["Age_Group"], row["Cancer_Type"])]
            cell[0] += 1
            for i, field in enumerate(MEASURES, start=1):
                cell[i] += float(row[field])
    return [
        {"age_group": age, "cancer_type": cancer, "records": values[0],
         **{f"mean_recorded_{field.lower()}": round(values[i] / values[0], 4)
            for i, field in enumerate(MEASURES, start=1)}}
        for (age, cancer), values in sorted(cells.items())
    ]


def coverage_chart(rows):
    """Create an SVG from computed record counts, suitable for GitHub."""
    ages = sorted({row["age_group"] for row in rows})
    cancers = sorted({row["cancer_type"] for row in rows})
    lookup = {(r["age_group"], r["cancer_type"]): r["records"] for r in rows}
    maximum = max(lookup.values(), default=1)
    width = 1040
    height = 230 + 29 * len(cancers)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Number of dataset records by age group and cancer label">',
        f'<rect width="{width}" height="{height}" fill="#f5f2ec"/>',
        '<rect width="1040" height="7" fill="#334f54"/>',
        '<g fill="#273d43" font-family="Arial,sans-serif">',
        '<text x="32" y="41" font-size="12" letter-spacing="2" font-weight="bold">DATASET COVERAGE / SOURCE AUDIT</text>',
        '<text x="32" y="79" font-family="Georgia,serif" font-size="31">Which groups are represented?</text>',
        '<text x="32" y="108" font-size="14">Counts of source rows, not numbers of patients or cancer cases.</text>',
        '<rect x="32" y="130" width="976" height="352" rx="8" fill="#ffffff"/>' if len(cancers) == 10 else
        f'<rect x="32" y="130" width="976" height="{62 + 29*len(cancers)}" rx="8" fill="#ffffff"/>',
    ]
    cell_width = 775 / max(1, len(ages))
    for i, age in enumerate(ages):
        x = 207 + i * cell_width
        parts.append(f'<text x="{x+cell_width/2}" y="161" text-anchor="middle" font-size="13" font-weight="bold">{escape(age)}</text>')
    for j, cancer in enumerate(cancers):
        y = 172 + 29*j
        parts.append(f'<text x="48" y="{y+17}" font-size="13">{escape(cancer)}</text>')
        for i, age in enumerate(ages):
            value = lookup.get((age, cancer), 0)
            x = 207+i*cell_width
            opacity = 0.12 + 0.78*value/maximum
            parts.extend([
                f'<rect x="{x}" y="{y}" width="{cell_width-5}" height="24" rx="3" fill="#527e84" fill-opacity="{opacity:.3f}"/>',
                f'<text x="{x+(cell_width-5)/2}" y="{y+17}" text-anchor="middle" fill="#172a2d" font-size="12" font-weight="bold">{value:,}</text>',
            ])
    parts.append(f'<text x="32" y="{height-18}" font-size="12" fill="#53666b">Source: global_cancer_predictions.csv. Time period, units and provenance are not established.</text>')
    parts.append("</g></svg>")
    return "".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("global_cancer_predictions.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()
    rows = summarise(args.input)
    if not rows:
        raise SystemExit("No data to summarise")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with (args.output_dir / "age_cancer_coverage.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    (args.output_dir / "coverage.svg").write_text(coverage_chart(rows), encoding="utf-8")
    summary = {"groups": len(rows), "rows": sum(row["records"] for row in rows),
               "smallest_group": min(row["records"] for row in rows),
               "largest_group": max(row["records"] for row in rows),
               "cells": rows}
    (args.output_dir / "coverage_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
