# Phase F — Investigation Priority Screening Methodology

## 1. Purpose

This document defines the investigation-priority screening methodology for the Great Britain Road Safety Analytics Project, using official STATS19 collision and casualty data for 2023–2025.

The purpose is to identify recurring combinations of recorded road and environmental characteristics that warrant further road-safety investigation.

This methodology must be committed to Git before running the new Phase F shortlist queries.

Phase E6 was exploratory and already identified some candidate patterns. Therefore, the Phase F screening is not independent of all prior observations. The rules below are fixed before generating the new Phase F shortlist.

## 2. Scope

**Study period:** 2023–2025 inclusive.

**Geographic scope:** Great Britain, according to the project datasets.

**Data sources:**
- Cleaned STATS19 collision data.
- Cleaned STATS19 casualty data.
- MySQL analytical tables created and validated in Phase D.
- Definitions and validation evidence from Phases B–E.

**Screening dimensions:**
- Road type
- Speed limit
- Light conditions

Each distinct combination is treated as one candidate group.

No external exposure data is available in this phase.

## 3. Unit of analysis

The collision table contains one record per collision.

The casualty table contains one record per casualty.

A single collision can involve multiple casualties.

Candidate groups are determined using collision attributes. Casualty counts and severity measures are then calculated using casualty records.

SQL queries must preserve the difference between collision-level and casualty-level measures.

Casualties must not be duplicated through incorrect joins.

## 4. Metric definitions

### 4.1 Recorded collisions

Number of distinct collision records within a candidate group and period.

### 4.2 Recorded casualties

Number of casualty records associated with collisions in that candidate group and period.

### 4.3 Recorded KSI casualties

Number of casualty records classified as fatal or serious.

The existing Phase E analytical definitions classify casualty severity codes 1 and 2 as fatal and serious respectively.

### 4.4 KSI share

KSI share (%) = (Recorded KSI casualties / Recorded total casualties) × 100.

This is a severity distribution measure among recorded casualties.

It is not a collision probability, population risk, journey risk, or exposure-adjusted measure.

### 4.5 Annual recurrence

Number of study years in which the candidate group has at least 30 recorded casualties.

Possible values are 0, 1, 2, and 3.

Annual casualty and KSI counts must also be reported separately so that recurrence is not misinterpreted as consistent severity or a statistically significant trend.

## 5. Predefined screening rule

A candidate must satisfy all of the following:

1. It represents one distinct road type × speed limit × light conditions combination.
2. It has at least 30 recorded casualties in each individual study year: 2023, 2024, and 2025.
3. It has an annual recurrence count of 3 under the definition above.

Eligible candidates are ranked by their total recorded KSI casualties across 2023–2025.

The first 10 candidates form the primary shortlist.

If fewer than 10 qualify, retain all qualifying candidates rather than changing the eligibility rule.

If candidates tie on total KSI casualties, rank them by:
1. Higher total recorded casualties across 2023–2025.
2. Ascending stored road type value.
3. Ascending stored speed limit value.
4. Ascending stored light conditions value.

The category-value tie-breakers are deterministic ordering rules, not safety judgments.

No weights, composite scores, or statistical risk scores will be created.

## 6. Category handling

Source category values must be interpreted using the official STATS19 documentation already inspected in earlier phases.

Null, unavailable, unknown, and other exceptional category values must not silently be treated as ordinary conditions.

The Phase F SQL implementation must report the treatment and counts of exceptional values before finalizing the shortlist.

The primary screening will retain recorded values rather than silently discarding records. Candidate groups with exceptional values must be clearly identified, and any interpretation limitations documented.

Category labels must not be invented.

## 7. Required shortlist fields

The shortlist must include:

- Candidate identifier.
- Road type.
- Speed limit.
- Light conditions.
- Recorded collisions, 2023–2025.
- Recorded casualties, 2023–2025.
- Recorded KSI casualties, 2023–2025.
- KSI share (%).
- Annual casualty counts for 2023, 2024, and 2025.
- Annual KSI counts for 2023, 2024, and 2025.
- Annual recurrence count.
- Data-quality notes.
- Exposure status.
- Primary screening rank.

Every candidate must have the exposure status:

**Not exposure-adjusted.**

The shortlist must retain burden, severity share, recurrence, and data-quality information as separate fields.

## 8. Interpretation rules

The shortlist is a descriptive investigation screen, not a ranking of road danger or individual risk.

High casualty counts may reflect higher traffic volumes, greater travel activity, larger road networks, or other factors that cannot be separated using the current data alone.

KSI share describes the composition of recorded casualties and does not measure the likelihood of injury for a road user.

Recurrence indicates that a category combination meets a reporting threshold across study years. It does not establish persistent excess risk.

Different candidate groups can overlap geographically or represent widespread road conditions.

Suitable interpretation language includes:

- "Recorded"
- "Associated with"
- "Observed"
- "Warrants further review"
- "May reflect"

Avoid unsupported statements of causation, danger, or increased risk.

## 9. Data-quality review

Before interpreting each shortlisted group, review:

- Missing or exceptional category values.
- Annual counts and their reconciliation with overall totals.
- Collision-to-casualty relationship integrity.
- Whether categories and reporting definitions are comparable across the study years.
- Known STATS19 reporting and severity-adjustment limitations.
- Geographic and other relevant data-quality caveats documented during previous phases.

Record relevant issues even when they do not disqualify a candidate.

## 10. Finding-card requirements

Each shortlisted candidate must receive one finding card containing:

1. Observed finding.
2. Evidence and reporting period.
3. Why the observation warrants review.
4. Alternative explanations.
5. Limitations and data-quality concerns.
6. Further evidence needed.

Every numerical statement must be traceable to a validated Phase F query or documented project result.

Finding cards must distinguish observations from hypotheses.

## 11. Further evidence

Depending on the candidate, further investigation may require:

- Traffic volumes or vehicle-distance exposure.
- Road-network length and road characteristics.
- Road-user and journey exposure.
- More precise geographic information.
- Local engineering or site investigations.
- Additional years of comparable data.
- Information on reporting and classification changes.

These datasets are not part of the current core screening and must not be assumed available.

## 12. Limitations of the screening method

The minimum annual casualty threshold of 30 is a project screening choice, not a statistical significance or safety threshold.

Selecting the top 10 by KSI burden prioritizes absolute recorded casualty counts rather than rates.

The method may exclude lower-volume contexts with high KSI shares.

The three-year study period is relatively short for establishing long-term recurrence.

The results are descriptive, and the project does not establish causal relationships.

All conclusions must acknowledge the absence of exposure denominators.

## 13. Reproducibility and change control

This methodology must be committed before Phase F shortlist generation.

Any later change to thresholds, ranking rules, category handling, or candidate definitions must be documented with:

- The original rule.
- The revised rule.
- The reason for the change.
- Whether results had already been inspected.
- The effect on shortlist selection, where applicable.

The original committed methodology must remain available through Git history.