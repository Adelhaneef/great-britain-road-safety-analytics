# Great Britain Road Safety Analytics | 2023–2025

An end-to-end data analytics and business intelligence project analysing recorded road collisions, casualty severity, recurring geographic patterns and potential road-safety investigation priorities across Great Britain.

The project transforms official Department for Transport (DfT) STATS19 data into a validated relational database, analytical reporting layer and interactive four-page Power BI dashboard.

**Project Deliverables**

- [Download the interactive Power BI dashboard](https://github.com/Adelhaneef/great-britain-road-safety-analytics/releases/latest)
- [Excel validation workbook](outputs/phase_g/road_safety_excel_validation.xlsx)
- [Explore the dashboard screenshots](#power-bi-dashboard)

The Power BI report uses imported data and can be explored
in Power BI Desktop without a running MySQL database.
A configured MySQL connection is required to refresh
the source data.

## Project Overview

Road-safety analysts and transport planners need to understand where recorded casualty burdens are concentrated, how severity patterns change over time and which recurring conditions warrant further investigation.

This project addresses four analytical questions:

- How have recorded collisions, casualties and casualty severity changed between 2023 and 2025?
- Which road-user groups account for the greatest recorded casualty and severity burdens?
- Which temporal, road-context and geographic patterns recur across the study period?
- Which combinations of recorded road conditions should be prioritised for further investigation?

**Intended stakeholders:** Road-safety analysts, local authorities, transport planners and policymakers.

## Key Metrics

| Metric | 2023–2025 |
|---|---:|
| Recorded collisions | 306,710 |
| Recorded casualties | 389,132 |
| Fatal casualties | 4,764 |
| Killed or seriously injured (KSI) casualties | 84,592 |
| Overall recorded KSI share | 21.74% |
| District-code categories | 353 |
| Recurring annual Top 20 district codes | 16 |
| Shortlisted investigation candidates | 10 |
| KSI casualties within the shortlist | 65,619 |

KSI share represents the proportion of recorded casualties classified as fatal or serious. It is not an exposure-adjusted measure of road-user risk.

## Technology Stack

| Technology | Application |
|---|---|
| Python and pandas | Data profiling, cleaning, validation and automation |
| MySQL | Relational database design, analytical SQL and reporting views |
| Microsoft Excel | Independent pivot-table validation and numerical reconciliation |
| Power BI | Semantic modelling, DAX, interactive reporting and dashboard design |
| Git and GitHub | Version control, documentation and reproducibility |

## Project Architecture

```mermaid
flowchart TD
    A[DfT STATS19 Source Data] --> B[Python Data Inspection]
    B --> C[Cleaning and Validation]
    C --> D[Processed Collision and Casualty Data]
    D --> E[MySQL Staging Tables]
    E --> F[Relational Analytical Tables]
    F --> G[SQL Analysis and Investigation Screening]
    F --> H[Independent Excel Validation]
    G --> I[MySQL Reporting Views]
    I --> J[Power BI Semantic Model]
    J --> K[DAX Analytical Measures]
    K --> L[Four Interactive Dashboard Pages]
```

The workflow preserves raw source data, documents transformations and reconciles key analytical results across Python, MySQL, Excel and Power BI.

## Dataset

**Source:** UK Department for Transport — STATS19 Road Safety Open Data.

**Geographic coverage:** Great Britain.

**Study period:** 2023–2025.

The project uses two primary datasets:

| Dataset | Analytical grain | Records |
|---|---|---:|
| Collisions | One row per recorded collision | 306,710 |
| Casualties | One row per recorded casualty | 389,132 |

Official data guides and supporting documentation were used to interpret category codes, investigate historical field differences and understand severity reporting limitations.

- [Official DfT data source](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data)
- [Verified source manifest](docs/source_manifest_verified.csv)
- [Dataset inspection notes](docs/phase_b_data_notes.md)

Raw and processed datasets are excluded from version control.

**Source snapshot:** Downloaded on 22 October 2026.

Source filenames, download dates, file sizes and SHA-256
checksums are recorded in the verified source manifest,
providing a reference for reproducing the original analysis.

## Power BI Dashboard

### 1. Executive Overview

Provides a high-level view of recorded collision and casualty burdens, severity composition, KSI share and year-over-year changes.

![Executive Overview](assets/dashboard/01-executive-overview.png)

### 2. Severity and Road Users

Examines road-user contributions to overall KSI, within-group severity composition and annual changes.

The analysis distinguishes between the total number of KSI casualties within a road-user group and the proportion of that group's recorded casualties classified as KSI.

![Severity and Road Users](assets/dashboard/02-severity-road-users.png)

### 3. Geography and Recurrence

Explores monthly calendar-day-normalised collision counts, weekday and hourly patterns, road-context conditions and recurring geographic casualty burdens.

Interactive field parameters support comparisons across road-context categories, while fixed three-year evidence identifies recurring district-code patterns.

![Geography and Recurrence](assets/dashboard/03-geography-recurrence.png)

### 4. Investigation Priorities

Presents a structured shortlist of recurring road-context combinations based on recorded KSI burden.

Candidate selection displays annual evidence, investigation hypotheses, suggested follow-up evidence and relevant data-quality limitations.

The shortlist is designed to support further investigation rather than predict future collisions or establish causation.

![Investigation Priorities](assets/dashboard/04-investigation-priorities.png)

## Key Analytical Findings

### Recorded severity composition

Recorded casualties decreased from 132,977 in 2023 to 127,883 in 2025. However, recorded KSI share increased from 20.80% to 22.91%.

This demonstrates why total casualty counts and severity composition should be examined together.

### Road-user differences

- Car occupants accounted for 37.90% of recorded KSI casualties.
- Motorcyclists had a recorded KSI share of 35.03%, compared with 15.60% for car occupants.

These results distinguish the absolute casualty burden from severity composition within each road-user group. They do not establish relative travel risk.

### Temporal and road-context patterns

- June had the highest pooled average daily collision count.
- Friday had the highest recorded weekday collision count.
- The 17:00–17:59 interval had the highest recorded hourly collision count.
- Single carriageways accounted for the largest recorded collision burden among road types.

### Geographic recurrence

Birmingham recorded the highest pooled district KSI count, with 1,505 KSI casualties.

Sixteen district codes appeared in the annual KSI Top 20 in all three study years, identifying persistent recorded casualty burdens that may warrant further investigation.

### Investigation priorities

The shortlisted road-context combinations accounted for 65,619 recorded KSI casualties, representing 77.57% of overall recorded KSI.

The highest-burden candidate was single carriageways with a posted speed limit of 30 mph in daylight conditions, accounting for 22,070 recorded KSI casualties.

Shortlist coverage measures historical recorded burden, not predictive accuracy or potential casualty reduction.

## Data Cleaning and Validation

Python and pandas were used to inspect and prepare the source datasets.

The validation process addressed:

- Schema consistency across annual source files.
- Missing values and data-type compatibility.
- Duplicate records and primary-key uniqueness.
- Collision-to-casualty relationship integrity.
- Geographic coordinate quality.
- Official category-code definitions.
- Historical classification differences.
- Severity reporting and adjustment considerations.
- Record-count reconciliation throughout the pipeline.

Original numeric category codes were preserved where classification ambiguities required explicit interpretation.

See [Cleaning Rules](docs/cleaning_rules.md) and [Data Validation Report](docs/phase_b_validation_report.md).

## MySQL Database and Analytical SQL

The database separates collision-level and casualty-level records to preserve their respective analytical grains.

A one-to-many relationship connects collisions to their associated casualties. Appropriate aggregation methods prevent duplicate inflation when analysing collision and casualty measures together.

The MySQL implementation includes:

- Staging and analytical tables.
- Primary and foreign key constraints.
- Supporting database indexes.
- Analytical queries using joins, aggregations, CTEs and window functions.
- Reconciliation queries.
- Five dedicated Power BI reporting views.

| Reporting view | Purpose |
|---|---|
| `vw_pbi_collisions` | Collision-level reporting |
| `vw_pbi_casualties` | Casualty-level reporting |
| `vw_pbi_district_recurrence` | Fixed geographic recurrence evidence |
| `vw_pbi_investigation_shortlist` | Investigation candidate summaries |
| `vw_pbi_investigation_annual` | Candidate-level annual evidence |

Technical references:

- [Database schema](sql/phase_d_schema.sql)
- [Database validation](docs/phase_d_validation_report.md)
- [MySQL reporting layer](docs/phase_h2_reporting_layer.md)
- [Analytical SQL scripts](sql/)

## Power BI Semantic Model

The Power BI report uses an Import-mode semantic model with separate collision and casualty fact tables, a shared calendar dimension and dedicated investigation evidence tables.

Single-direction relationships maintain predictable filter behaviour and preserve the distinction between collision-level and casualty-level analysis.

Reusable DAX measures support:

- Collision and casualty counts.
- Fatal, serious and KSI casualty counts.
- Severity composition and percentage measures.
- Road-user contributions.
- Year-over-year comparisons.
- Fixed-period geographic and investigation evidence.

The report also includes interactive field parameters, coordinated year slicers, page navigation and bookmark-based reset controls.

![Power BI Semantic Model](assets/dashboard/05-semantic-model.png)

- [Semantic model documentation](docs/phase_h4_semantic_model.md)
- [DAX measure documentation](docs/phase_h5_dax_measures.md)
- [DAX source files](dax/phase_h5/)
- [Measure reconciliation](docs/phase_h6_measure_reconciliation.md)

## Investigation Screening Methodology

The investigation screening process groups recorded casualties by combinations of road type, posted speed limit and lighting conditions.

Candidate combinations must contain at least 30 recorded casualties in each study year. Eligible combinations are ranked by their pooled three-year KSI counts, and the ten highest-burden combinations are shortlisted.

Each candidate is supported by:

- Annual casualty and KSI evidence.
- Recorded severity composition.
- Investigation hypotheses.
- Recommended additional evidence.
- Candidate-specific interpretation limitations.

This approach prioritises recurring recorded casualty burdens while avoiding unsupported causal or predictive claims.

- [Screening methodology](docs/phase_f_screening_methodology.md)
- [Investigation shortlist SQL](sql/phase_f_investigation_shortlist.sql)
- [Candidate finding cards](docs/phase_f_finding_cards/)

## Independent Excel Validation

Excel was used as an independent reconciliation layer to verify key results generated through the analytical pipeline.

Pivot tables and reconciliation checks were used to compare annual record counts, severity distributions and selected analytical classifications.

Key results were subsequently reconciled against the Power BI DAX implementation.

- [Excel validation report](docs/phase_g_validation_report.md)
- [Excel reconciliation SQL](sql/phase_g_excel_reconciliation.sql)

## Repository Structure

```text
RoadAnalysisProject/
├── assets/
│   └── dashboard/       Dashboard and semantic model screenshots
├── data/                Local raw and processed datasets
├── dax/                 DAX measures and validation queries
├── docs/                Methodology and technical documentation
├── outputs/             Analytical output artifacts
├── powerbi/
│   └── themes/          Power BI report theme
├── scripts/             Python preparation and validation scripts
│   └── database/        Database loading and automation scripts
├── sql/                 MySQL schema, analysis and reporting views
├── .env.example         Environment configuration template
├── .gitignore           Version control exclusions
├── requirements.txt     Python dependencies
└── README.md
```

## Reproducing the Project

The project was developed using Python, MySQL 8, Microsoft Excel and Power BI Desktop on Windows.

The general reproduction workflow is:

1. Obtain the source datasets and official data guides using the verified source manifest.
2. Create a Python virtual environment and install the dependencies listed in `requirements.txt`.
3. Configure local database credentials using `.env.example` as a template.
4. Execute the Python inspection, preparation and validation scripts.
5. Create the MySQL database schema and populate the staging and analytical tables.
6. Run the analytical SQL queries and reporting-view definitions.
7. Reconcile analytical results using the documented validation procedures.
8. Configure the Power BI data connection and semantic model.

Supporting resources:

- [Environment setup](docs/environment.md)
- [Python scripts](scripts/)
- [Database implementation](scripts/database/)
- [SQL scripts](sql/)
- [Power BI blueprint](docs/phase_h_dashboard_blueprint.md)

Database credentials and local source datasets are not included in the repository.

- [Verified source files and checksums](docs/source_manifest_verified.csv)
- [Data preparation script](scripts/prepare_data.py)
- [Database loading and validation](docs/phase_d_validation_report.md)
- [Reporting-layer execution order](docs/phase_h2_reporting_layer.md)


## Analytical Limitations

- STATS19 represents recorded road collisions and casualties, not every collision occurring in Great Britain.
- Recorded counts do not account for traffic volumes, distance travelled or other exposure denominators.
- KSI share measures recorded severity composition rather than the probability of injury during travel.
- Monthly calendar-day normalisation adjusts for differences in month length, not traffic exposure.
- Posted speed limits do not represent actual vehicle speeds.
- Geographic recurrence uses recorded district codes rather than harmonised administrative boundaries or repeated collision locations.
- Changes in severity reporting practices and historical classifications affect interpretation and comparability.
- Investigation hypotheses require additional evidence before causal conclusions can be established.

## Potential Future Improvements

- Incorporate traffic-volume and road-user exposure data.
- Examine adjusted severity estimates alongside recorded severity.
- Integrate road-network and geographic boundary datasets.
- Investigate spatial clusters at a more granular geographic level.
- Automate the ingestion of subsequent annual data releases.

These enhancements are outside the scope of the current implementation.

## Data Attribution

Department for Transport, UK Government — STATS19 Road Safety Open Data and associated official documentation.

Source: https://www.gov.uk/government/statistical-data-sets/road-safety-open-data

This is an independent portfolio project and is not an official Department for Transport publication.