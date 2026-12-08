# Exploring Global Cancer Patterns and Associated Risk Factors

Across 160,000 records, none of the 48 numerical associations between the supplied factor and outcome fields had an absolute Pearson correlation as large as 0.007. That remained true after centering the values within each country label. The project examines the coverage and structure of the dataset alongside these relationships, with particular attention to what the records can establish.

![Cancer Record Atlas showing record coverage, filters and risk-label distribution](docs/screenshots/desktop-coverage.jpg)

[Relationships](docs/screenshots/desktop-relationships.jpg) | [Source audit](docs/screenshots/desktop-quality.jpg)

Mobile: [Record coverage](docs/screenshots/mobile-coverage.jpg) | [Relationships](docs/screenshots/mobile-relationships.jpg) | [Source audit](docs/screenshots/mobile-quality.jpg)

## Understanding the source

The original `global_cancer_predictions.csv` has 23 columns covering country labels, age groups, cancer labels, risk labels and numerical fields relating to outcomes, lifestyle, healthcare and socioeconomic conditions.

The observation process, source provider, population denominators and units of the incidence, mortality and prevalence fields are not established. The file also has no observation date. Its rows must not be interpreted as individual patients, confirmed cancer cases or official national statistics.

| Data characteristic | Result |
| --- | ---: |
| Records | 160,000 |
| Country labels | 51 |
| Age groups | 5 |
| Cancer labels | 10 |
| Risk labels | 8 |
| Distinct four-label combinations | 20,389 |
| Combinations occurring more than once | 20,330 |
| Exact duplicate rows | 0 |
| Missing values | 0 |
| Invalid numerical values | 0 |

The audit preserves the original files and checks their Git blob fingerprints. Repeated label combinations are retained because they are not necessarily duplicate observations.

## Record coverage

The atlas contains an interactive matrix of the 50 age-group and cancer-label combinations. Country and risk-label filters change the matrix; selecting a cell sets the age and cancer filters. Country counts, risk-label shares and recorded outcome means respond to all four filters.

Across the entire dataset, the 50 age/cancer cells contain between 3,071 and 3,308 rows each. The eight risk labels are also represented in similar proportions.

| Risk label | Rows |
| --- | ---: |
| Alcohol | 19,931 |
| Diet | 19,811 |
| Genetic | 20,228 |
| Inactivity | 19,822 |
| Obesity | 20,067 |
| Pollution | 19,957 |
| Radiation | 19,974 |
| Tobacco | 20,210 |

These counts describe the composition of the file. The relatively even coverage cannot establish that the underlying conditions or risk factors are equally common in the population.

The coverage explorer aggregates counts by the four label dimensions and precomputes arithmetic outcome means for all filter combinations containing at least ten rows. Means are omitted for smaller groups. This limits direct disclosure of small-group values but does not guarantee anonymisation, including against differencing across overlapping groups.

## Numerical relationships

![Pooled and within-country correlations with an explicitly labelled detailed country-correlation scale](docs/screenshots/desktop-relationships.jpg)

I examined 16 numerical factors against the three outcome fields, producing 48 pooled Pearson correlations. All 48 had an absolute value below 0.007.

| Recorded factor | Outcome field | Pooled Pearson r |
| --- | --- | ---: |
| Obesity | Prevalence | 0.006740 |
| Family history | Incidence | 0.006601 |
| Treatment coverage | Mortality | 0.004868 |
| Air quality index | Prevalence | -0.004642 |
| Health infrastructure index | Prevalence | 0.004415 |

The table is ordered by absolute correlation, not medical importance.

### Accounting for country-label means

A pooled correlation can reflect differences between groups rather than relationships within those groups. I therefore centered both numerical variables within each country label and calculated the correlation using the centered observations.

For a factor x and outcome y, the method subtracts the corresponding country-label means from each recorded value before calculating Pearson r. Equivalently, it pools the within-group sums of squared deviations and cross-products. It does not average the 51 separate country correlations.

The largest absolute centered correlation was 0.006788, again between obesity and prevalence. The corresponding pooled value was 0.006740, a difference of approximately 0.000048. Centering did not reveal a substantial linear relationship in these data.

The atlas also displays separate correlations for each country label. For the obesity and prevalence fields, those values range from approximately -0.0323 to 0.0493. The user can retain the full correlation scale or explicitly switch the country chart to a narrower scale to inspect that variation. Any points outside the selected display range are counted and reported.

The analysis is descriptive. Centering does not account for other confounding variables, establish independent observations or test medical effects. Near-zero correlations in this file do not contradict established research about cancer risk.

## Source and geographical checks

![Source audit showing data integrity and country lookup reconciliation](docs/screenshots/desktop-quality.jpg)

The two accompanying geographical lookup files require additional preparation. Three labels do not match directly:

| Source label | Lookup label |
| --- | --- |
| DR Congo | Congo - Kinshasa |
| United Kingdom | UK |
| United States | US |

Thirteen directly matched coordinates have latitude values outside the valid range. The supplied Australian row, for instance, stores -25.274398 under longitude and 133.775136 under latitude. The preparation script reads those columns in the reversed order and applies the three explicit name mappings. All 51 derived lookup labels have coordinates within the numerical latitude and longitude ranges. Their precise positions have not been independently verified.

The audit also found multiple recorded life-expectancy values and multiple GDP-per-capita values within every country label. That makes it especially important to avoid treating the rows as independent national measurements.

## Running the analysis

The analytical scripts use the Python standard library. Python 3.11 is used in the automated workflow.

```bash
python -m unittest -v test_audit test_geography test_summarise test_associations test_cancer_atlas
python audit.py --expect-original
python geography.py
python summarise.py
python associations.py
python cancer_atlas.py
```

Open `results/atlas.html` locally in a browser. The report runs offline.

| File | Purpose |
| --- | --- |
| `audit.py` | Source identity, schema and record integrity |
| `geography.py` | Lookup matching and coordinate checks |
| `summarise.py` | Age and cancer-label coverage summaries |
| `associations.py` | Pooled correlations and risk-label summaries |
| `cancer_atlas_data.py` | Filter aggregates and within-country correlation calculations |
| `cancer_atlas.py` | Interactive report generator |
| `results/atlas.json` | Aggregated report data |
| `results/atlas.html` | Offline report |

The original Power BI report is retained. The atlas reconciles its row counts, risk-label and age/cancer means, and pooled correlations against the earlier analytical scripts. The [recorded association results](docs/verified-associations.json) are available for reference.

The [automated validation](https://github.com/LeonardLeo/Exploring-Global-Cancer-Patterns-and-Associated-Risk-Factors/actions/runs/47967625115) passed all 12 Python tests, the complete original-data pipeline and Chromium browser checks at 1366 and 390 pixels. The screenshots were captured from that run.

## Limitations

The source and redistribution terms remain unverified. There are no established population denominators, measurement units or observation dates. The file does not support estimates of cancer incidence by country, time trends, individual disease risk or causal conclusions. The value of the analysis is in exploring the supplied records and checking the assumptions required to interpret them.
