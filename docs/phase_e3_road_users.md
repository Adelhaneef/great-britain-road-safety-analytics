# Phase E3 — Severity and Road Users

## 1. Objective

Investigate which road-user categories account for the greatest numbers of recorded fatal and serious casualties in Great Britain during 2023–2025.

Compare absolute casualty counts, killed or seriously injured (KSI) counts, within-group KSI shares, and annual changes.

**Database:** `road_analysis`  
**SQL script:** `sql/phase_e_road_users.sql`  
**Source:** Department for Transport STATS19 casualty data, 2023–2025

## 2. Data and Definitions

The analysis uses the `casualties` analytical table.

- **Total casualties:** 389,132
- **KSI casualties:** 84,592
- **KSI definition:** `casualty_severity IN (1, 2)`
- **Study period:** 2023–2025

Each record represents one casualty. A collision may involve multiple casualties.

### Road-user classification

Road-user groups were constructed using the official STATS19 casualty-type code list.

| Road-user group | Casualty-type codes |
|---|---|
| Pedestrians | 0 |
| Cyclists | 1 |
| Motorcyclists | 2, 3, 4, 5, 97 |
| Car occupants | 9 |
| Taxi/private-hire occupants | 8 |
| Bus, coach and minibus occupants | 10, 11 |
| Goods vehicle occupants | 19, 20, 21, 98 |
| Mobility scooter riders | 22 |
| Other specified road users | 16, 17, 18 |
| Other or unknown | -1, 90, 99 |
| Classification review | 23, 33 |

Original category codes remain unchanged in the database.

## 3. Key Findings

### 3.1 Road-user categories with high KSI counts

The preliminary casualty-type analysis identified the following major contributors to recorded KSI casualties:

| Casualty type | KSI casualties |
|---|---:|
| Car occupants (code 9) | 32,059 |
| Pedestrians (code 0) | 18,226 |
| Cyclists (code 1) | 11,689 |
| Motorcycle over 500cc (code 5) | 7,139 |
| Motorcycle 125cc and under (code 3) | 5,972 |

These are individual casualty-type codes, not the final aggregated road-user groups.

The grouped SQL analysis combines relevant motorcycle categories and other vehicle categories to support broader comparisons.

### 3.2 Differences in severity composition

The proportion of recorded casualties classified as KSI varies across casualty types.

Examples:

| Casualty type | KSI share |
|---|---:|
| Car occupants | 15.60% |
| Pedestrians | 31.20% |
| Cyclists | 25.64% |
| Motorcycle over 500cc | 52.20% |

A high KSI share means a larger proportion of recorded casualties within that category were killed or seriously injured.

It does not establish a higher injury risk per journey or kilometre travelled.

### 3.3 Annual trends

The SQL analysis calculated annual casualty and KSI counts for each road-user group and year-over-year changes.

Annual comparisons use the previous year's KSI count as the denominator.

Changes in recorded counts should be investigated alongside reporting practices, classification limitations, and exposure data before drawing stronger conclusions.

## 4. Classification Limitations

### 4.1 Code 23

The official reference workbook contains conflicting descriptions for `casualty_type = 23`:

- Electric motorcycle rider or passenger
- Personal Powered Transporter

The project does not assume which description applies to each record.

### 4.2 Code 33

Code 33 appears in the historical conversion documentation but is absent from the main casualty-type code list.

The project preserves code 33 without assigning an unsupported road-user label.

### 4.3 Classification review group

Codes 23 and 33 are retained in a separate classification-review group.

- **Records:** 4,576
- **Unmapped records:** 0

This ensures that ambiguous records remain visible and included in overall casualty totals.

## 5. SQL Techniques

The analysis uses:

- `CASE` for road-user classification.
- `GROUP BY` for road-user and annual summaries.
- Conditional `SUM()` for fatal, serious, and KSI casualty counts.
- Window functions for percentage shares.
- `LAG()` for year-over-year comparisons.
- `NULLIF()` to prevent division by zero.
- Reconciliation checks to detect missing or unmapped records.

## 6. Validation

Eight SQL queries were executed successfully.

The final classification reconciliation confirmed:

| Metric | Result |
|---|---:|
| Total casualties | 389,132 |
| KSI casualties | 84,592 |
| Classification-review records | 4,576 |
| Unmapped records | 0 |
| Reconciliation status | PASS |

## 7. Interpretation and Limitations

The analysis describes recorded casualty patterns rather than exposure-adjusted road risk.

Absolute KSI counts and within-group KSI shares answer different questions and must not be treated as interchangeable.

Small road-user groups may have unstable percentages.

The analysis does not establish causation.

The classification-review category must remain visible in subsequent analysis and dashboard documentation.

## 8. Next Phase

**Phase E4 — Temporal and Road-Condition Patterns**

Investigate recorded collision and casualty patterns by:

- Month
- Day of week
- Hour of day
- Road type
- Speed limit
- Light conditions

Distinguish collision counts from casualty counts and avoid unsupported causal conclusions.
