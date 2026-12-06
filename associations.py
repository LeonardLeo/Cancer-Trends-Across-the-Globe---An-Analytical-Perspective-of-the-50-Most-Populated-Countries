"""Explore recorded risk-factor relationships without interpreting them as medical effects."""
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, correlation
from xml.sax.saxutils import escape

OUTCOMES = ("Incidence", "Mortality", "Prevalence")
FACTORS = ("Tobacco_Use_%", "Alcohol_Consumption_Liters", "Physical_Activity_%",
           "Obesity_%", "Air_Quality_Index", "UV_Radiation", "Family_History_%",
           "Genetic_Mutation_%", "Treatment_Coverage_%", "Health_Expenditure_%GDP",
           "Health_Infrastructure_Index", "Urban_Population", "Education_Index",
           "GDP_per_Capita", "Life_Expectancy", "Population_Density")


def analyse(path):
    """Calculate row-level Pearson correlations and group means from the entire file."""
    columns = {name: [] for name in OUTCOMES + FACTORS}
    groups = defaultdict(list)
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            values = {name: float(row[name]) for name in columns}
            if not all(math.isfinite(value) for value in values.values()):
                raise ValueError("Non-finite value in source")
            for name, value in values.items():
                columns[name].append(value)
            groups[row["Risk_Factors"]].append(tuple(values[name] for name in OUTCOMES))
    if len(columns["Incidence"]) < 2:
        raise ValueError("At least two records are needed")
    relationships = []
    for factor in FACTORS:
        for outcome in OUTCOMES:
            try:
                r = correlation(columns[factor], columns[outcome])
            except ValueError:
                r = None
            relationships.append({"factor": factor, "outcome": outcome,
                                  "pearson_r": round(r, 6) if r is not None else None})
    summaries = [{"risk_label": label, "records": len(values),
                  **{f"mean_recorded_{name.lower()}": round(mean(v[i] for v in values), 4)
                     for i, name in enumerate(OUTCOMES)}}
                 for label, values in sorted(groups.items())]
    strongest = sorted((r for r in relationships if r["pearson_r"] is not None),
                       key=lambda r: abs(r["pearson_r"]), reverse=True)[:5]
    return {"rows": len(columns["Incidence"]), "relationships": relationships,
            "risk_label_summaries": summaries, "largest_absolute_correlations": strongest,
            "interpretation": "Descriptive associations within unverified records only. No inference about individual or national cancer risk."}


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def correlation_chart(report):
    """Use a fixed -1 to +1 scale so very small correlations are not exaggerated."""
    height = 215 + len(FACTORS)*28
    values = {(r["factor"], r["outcome"]): r["pearson_r"] for r in report["relationships"]}
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img" aria-label="Descriptive correlations between recorded numerical factors and outcomes">',
             f'<rect width="1000" height="{height}" fill="#f5f2ec"/>',
             '<rect width="1000" height="8" fill="#334f54"/>',
             '<g fill="#273d43" font-family="Arial,sans-serif">',
             '<text x="32" y="40" font-size="12" font-weight="bold" letter-spacing="2">EXPLORATORY DATA ANALYSIS</text>',
             '<text x="32" y="78" font-size="30" font-family="Georgia,serif">Relationships in the recorded values</text>',
             '<text x="32" y="106" font-size="14">Pearson correlation, fixed scale from -1 to +1. Zero means no linear association.</text>']
    for i, outcome in enumerate(OUTCOMES):
        parts.append(f'<text x="{390+i*225}" y="145" text-anchor="middle" font-size="15" font-weight="bold">{outcome}</text>')
    for i, factor in enumerate(FACTORS):
        y = 160+i*28
        parts.append(f'<text x="32" y="{y+17}" font-size="13">{escape(factor.replace("_", " "))}</text>')
        for j, outcome in enumerate(OUTCOMES):
            value = values[(factor, outcome)]
            opacity = abs(value) if value is not None else 0
            colour = "#39776e" if value is not None and value >= 0 else "#ae6849"
            x = 282+j*225
            parts.append(f'<rect x="{x}" y="{y}" width="216" height="25" rx="3" fill="#ffffff"/>')
            parts.append(f'<rect x="{x}" y="{y}" width="216" height="25" rx="3" fill="{colour}" fill-opacity="{opacity:.3f}"/>')
            label = f"{value:+.4f}" if value is not None else "N/A"
            parts.append(f'<text x="{x+108}" y="{y+17}" text-anchor="middle" font-size="13">{label}</text>')
    parts.extend([f'<text x="32" y="{height-19}" font-size="12">Unverified source records. Correlation does not establish causation or clinical risk.</text>', '</g></svg>'])
    return "".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("global_cancer_predictions.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()
    report = analyse(args.input)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.output_dir / "correlations.csv", report["relationships"])
    write_csv(args.output_dir / "risk_label_summary.csv", report["risk_label_summaries"])
    (args.output_dir / "associations.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    (args.output_dir / "correlations.svg").write_text(correlation_chart(report), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
