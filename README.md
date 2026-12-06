# Exploring Global Cancer Patterns and Associated Risk Factors

This project explores how cancer-related data can be organised and presented in Power BI. The original report brings together information about cancer types, age groups, countries, lifestyle factors and healthcare indicators. The accompanying Python analysis checks the underlying files and helps explain what can actually be learned from them.

A useful starting question is whether the data supports the conclusions a reader might expect to draw. For example, comparing cancer rates across countries requires a clear definition of the population being studied. Studying changes over time requires dates. Neither requirement can be established from the supplied CSV, so this project explores the records themselves rather than presenting them as official cancer statistics.

## Understanding the dataset

The original `global_cancer_predictions.csv` contains 160,000 records and 23 columns. Each record has a country, age group, cancer label and risk factor label, followed by numerical values describing outcomes and other characteristics.

In epidemiology, incidence normally refers to new cases over a specified period, mortality to deaths, and prevalence to existing cases within a population. The supplied file does not explain whether its three outcome fields represent counts, rates or generated values. Their units and population denominators are not established.

| Group | Examples |
| --- | --- |
| Demographic and geographical information | Country, Age_Group |
| Cancer and risk labels | Cancer_Type, Risk_Factors |
| Outcome fields | Incidence, Mortality, Prevalence |
| Lifestyle and environment | Tobacco use, alcohol consumption, physical activity, obesity, air quality and UV radiation |
| Healthcare | Health expenditure, treatment coverage and infrastructure |
| Economic and social indicators | GDP per capita, education index, life expectancy and population density |

For example, the first row carries the labels Turkey, age 15 to 24, Lung and Obesity. Its incidence field contains 44 and its mortality field contains 457. Without knowing the units and the populations involved, it would be wrong to describe these values as 44 new cases and 457 deaths in that demographic.

The filename refers to predictions, but the source does not establish how those predictions were produced or validated. Whether the data represents real observations, simulations or another type of generated record remains unconfirmed.

## Checking the original files

The Python audit checks the exact bytes of the source against its original Git identifier. It then reads every row and examines the column structure, missing values, numerical fields and exact duplicates.

| Check | Result |
| --- | ---: |
| Records | 160,000 |
| Columns | 23 |
| Country labels | 51 |
| Age groups | 5 |
| Cancer labels | 10 |
| Risk factor labels | 8 |
| Exact duplicate rows | 0 |
| Missing values detected | 0 |
| Invalid numerical values detected | 0 |
| Distinct country, age, cancer and risk label combinations | 20,389 |
| Label combinations appearing more than once | 20,330 |

The historical project name referred to the 50 most populated countries, but the source contains 51 country labels. It does not include a reference population ranking that explains this selection. The current title therefore avoids specifying a population ranking.

Life expectancy and GDP per capita vary between records for all 51 countries. This makes it particularly important not to assume that each row is a separate national measurement or patient record. Repeated label combinations are common, although no two complete rows are identical.

There is no date or year column. The project is therefore about exploring the supplied records, not establishing historical trends in cancer incidence.

## Exploring age groups and cancer labels

The summary script groups the original records by age and cancer label. This helps a reader see how much of the file belongs to each combination.

All 50 combinations of the five age groups and ten cancer labels are present. The smallest contains 3,071 rows and the largest contains 3,308. For example, there are 3,308 rows labelled Neuroblastoma and age 65 or over. That number describes the contents of the file, not the number of older adults affected by neuroblastoma.

The [complete verified analysis](https://github.com/LeonardLeo/Exploring-Global-Cancer-Patterns-and-Associated-Risk-Factors/actions/runs/47639279106) includes a generated chart and a CSV of the counts and arithmetic means of the three outcome fields. The means describe recorded numerical values only. They should not be interpreted as comparable national cancer rates.

## Preparing the geographical information

The two other CSV files contain country names, continent codes and coordinates. A map needs a reliable connection between those files and the main dataset. Different names for the same country can leave records unmatched. Incorrectly ordered coordinates can place a country in the wrong part of the world.

The geographical audit found three country labels that did not match either lookup directly:

| Main dataset | Lookup name |
| --- | --- |
| DR Congo | Congo - Kinshasa |
| United Kingdom | UK |
| United States | US |

The audit also found 13 matching records with latitude values outside the valid range. Australia's original row provides a useful illustration. The file stores minus 25.274398 under longitude and 133.775136 under latitude. These values are consistent with the two column headings having been reversed.

The preparation script uses explicit name mappings and reads the coordinate columns in the corrected order. It produces a separate lookup with all 51 country labels and checks the numerical coordinate ranges. The original files are preserved.

A valid numerical range does not establish a correct geographical position. The precise coordinates have not been independently checked against an authoritative reference.

## Opening the Power BI report

Download the [original PBIX file](Cancer%20Trends%20Across%20the%20Globe%20-%20An%20Analytical%20Perspective%20of%20the%2050%20Most%20Populated%20Countries.pbix) and open it in [Power BI Desktop](https://powerbi.microsoft.com/desktop/).

Power BI allows a reader to filter charts and explore different parts of a dataset. The existing report is retained as the original visual exploration. The newer Python scripts are separate from the PBIX and do not automatically update its data model, measures or maps.

The report has not been opened or retested in Power BI Desktop during this review. Existing national totals, geographic positions and any interpretation of the data as real health statistics need to be reconsidered before using the report publicly.

## Running the analysis

Python 3.11 was used for testing. The scripts use the Python standard library, so no additional packages are required.

Clone the repository, open a terminal in its root folder and run:

```bash
python -m unittest -v test_audit test_geography test_summarise
python audit.py --expect-original
python geography.py
python summarise.py
```

The first command checks the code using small controlled examples. The next three execute the analysis against the complete original dataset and its two geographical lookup files.

The results folder contains the following files:

| Output | Contents |
| --- | --- |
| data_audit.json | Source identity, ranges, missing values and group counts |
| geography_audit.json | Original matching and coordinate problems |
| country_lookup.csv | Derived country lookup |
| age_cancer_coverage.csv | Counts and descriptive means by age and cancer label |
| coverage_summary.json | Machine-readable summary |
| coverage.svg | Generated record coverage chart |

All six automated tests and the complete Python workflow passed on GitHub Actions. The [execution logs](https://github.com/LeonardLeo/Exploring-Global-Cancer-Patterns-and-Associated-Risk-Factors/actions/runs/47639279106) record the actual results, and the uploaded artifact contains the generated files.

## How the code fits together

```text
audit.py          Checks the main dataset and verifies source identity
geography.py      Validates and prepares the country lookup
summarise.py      Calculates descriptive summaries and creates a chart
test_*.py         Regression tests for each stage
*.csv             Original data and geographical lookup files
*.pbix            Original Power BI report
```

The scripts are kept separate so that a reader can understand one stage without needing to understand the entire project.

## What the analysis can and cannot establish

A credible comparison of cancer incidence between countries requires verified figures, a defined observation period, appropriate population denominators and often age-standardised rates. A study of trends requires repeated measurements across time. Examining whether a risk factor contributes to cancer requires a suitable study design and consideration of other variables that might explain an association.

Those requirements cannot be established from this file alone. The useful outcome here is a reproducible reporting and data-validation workflow, with a clear distinction between the contents of a dataset and conclusions that can legitimately be drawn from it.
