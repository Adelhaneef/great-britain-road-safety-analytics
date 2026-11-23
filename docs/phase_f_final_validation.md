# Phase F — Final Validation and Completion Report

## 1. Project context

**Project:** Great Britain Road Safety Analytics  
**Phase:** F — Interpret Results and Select Investigation Priorities  
**Study period:** 2023–2025  
**Data source:** Official Department for Transport STATS19 collision and casualty records  
**Database:** MySQL (`road_analysis`)  
**Status:** Numerical and structural validation passed; final Git commit pending.

## 2. Phase objective

Convert validated SQL analysis into defensible road-safety investigation findings.

The work must:

1. Use predefined screening criteria.
2. Select investigation candidates using reproducible rules.
3. Keep casualty burden, severity share, recurrence, and data quality separate.
4. Avoid unsupported causal and exposure-adjusted risk claims.
5. Produce one complete finding card for each shortlisted candidate.

## 3. Screening methodology

The screening methodology was documented and committed before generating the new Phase F shortlist.

**Methodology commit:** `4cb93b4`

Candidates were defined by combinations of:

- Road type
- Speed limit
- Light conditions

Eligibility required at least 30 recorded casualties in each study year.

The top 10 eligible candidates were selected by total recorded fatal and serious casualties (KSI), using predefined deterministic tie-breaking rules.

The methodology was informed by earlier exploratory Phase E analysis and is not claimed to be independent of all previously observed results.

No composite risk score was created.

## 4. Shortlist validation

**Phase F2 commit:** `19aa952`

Ten candidates were selected.

Independent MySQL checks confirmed:

- Recorded collision counts.
- Recorded casualty totals.
- Recorded KSI totals.
- Annual casualty counts.
- Annual KSI counts.
- Candidate eligibility.
- Ranking and shortlist boundary.

The 10 shortlisted combinations matched the independently generated ranking.

The 10th candidate recorded 1,834 KSI casualties, compared with 1,287 for the 11th-ranked combination.

The official STATS19 data guide was used to verify category definitions.

## 5. Interpretation validation

**Phase F3 commit:** `87af4ac`

Annual casualty counts, KSI counts, and severity shares were reviewed for 2023–2025.

The interpretation report distinguishes:

- Absolute recorded casualty burden.
- KSI share among recorded casualties.
- Annual count changes.
- Annual percentage-point changes.
- Alternative explanations and limitations.

The findings are descriptive and do not establish causation.

## 6. Finding-card completion

**Phase F4 commit:** `416b300`

Ten individual finding-card documents were created:

- F-01.md
- F-02.md
- F-03.md
- F-04.md
- F-05.md
- F-06.md
- F-07.md
- F-08.md
- F-09.md
- F-10.md

Each card contains:

1. Observed finding.
2. Evidence and reporting period.
3. Why the observation warrants review.
4. Alternative explanations.
5. Limitations and data quality.
6. Further evidence needed.
7. Investigation conclusion.

## 7. Final quality-assurance results

### 7.1 Structural audit

**Result: PASSED — 10/10 cards**

All ten cards contain the required sections and an investigation conclusion.

An earlier audit identified missing sections in F-02. Those sections were added, and the structural audit subsequently passed.

### 7.2 Three-year numerical evidence audit

**Result: PASSED — 10/10 cards**

Validation script:

`scripts/validate_phase_f_cards.py`

The script verified each candidate's recorded:

- Collision count.
- Casualty total.
- KSI casualty total.

The verified values were compared against the previously validated Phase F2 shortlist results.

### 7.3 Annual evidence audit

**Result: PASSED — 10/10 cards**

Validation script:

`scripts/validate_phase_f_annual.py`

The script verified:

- Annual casualty totals.
- Annual KSI counts.
- Annual KSI shares.

All 30 annual candidate-year records passed.

### 7.4 Wording review

A wording scan was performed to identify potentially unsupported causal claims, problematic terminology, ordinal errors, and suspicious character sequences.

The identified `3th` ordinal error and missing-space formatting issue were corrected.

Statements explicitly rejecting causal conclusions were retained.

The wording scan was a targeted terminology review rather than a comprehensive semantic audit.

### 7.5 Validation scope

The automated checks validate specified numerical fields and document structure.

They do not independently verify every number appearing in narrative paragraphs, every interpretation, or every possible data-quality issue.

The scripts use previously validated reference figures rather than performing new queries against MySQL.

These limitations should be considered when describing the validation process.

## 8. Data-quality considerations

The shortlist review identified:

- 11 collision records with missing geographic coordinates.
- No non-missing shortlisted coordinates outside the project's approximate geographic screening bounds.
- 34 shortlisted collision records containing the exceptional `EHEATHROW` district identifier.

These issues were documented without automatically excluding affected records.

The exceptional screening category `-1` was identified in the broader dataset but did not appear among the 10 shortlisted combinations.

Geographic data-quality limitations remain relevant to any future mapping or spatial analysis.

## 9. Analytical limitations

The investigation shortlist is not exposure-adjusted.

The project does not currently have suitable denominators for calculating traffic-volume-based or vehicle-distance-based casualty rates.

The findings therefore do not establish:

- The probability of a collision.
- Individual road-user injury risk.
- Causal relationships between recorded conditions and casualties.
- The effectiveness of particular road-safety interventions.

Additional limitations include:

- The three-year observation period.
- Reporting and severity-classification differences.
- Potential changes in travel patterns.
- Differences in road-network prevalence.
- Variation in road-user composition.
- Candidate selection based on recorded casualty burden.

The shortlist identifies descriptive investigation priorities, not definitive rankings of road danger.

## 10. Reproducibility

The Phase F work is recorded in version-controlled SQL, Python, and Markdown files.

Key artifacts include:

- `docs/phase_f_screening_methodology.md`
- `sql/phase_f_investigation_shortlist.sql`
- `docs/phase_f_shortlist_validation.md`
- `sql/phase_f_annual_severity.sql`
- `docs/phase_f_interpretation.md`
- `docs/phase_f_finding_cards/`
- `scripts/validate_phase_f_cards.py`
- `scripts/validate_phase_f_annual.py`
- `docs/phase_f_final_validation.md`

The screening methodology, SQL results, supporting interpretations, and finding cards are documented separately to support review and traceability.

## 11. Phase F completion assessment

The original Phase F completion requirement was:

**Every shortlisted candidate has a finding card.**

The project satisfies this requirement.

Ten shortlisted candidates have ten corresponding finding cards.

The structural audit and specified numerical validation checks passed.

**Phase F assessment: Completion criteria satisfied, subject to successful final repository commit.**

## 12. Next phase

The next project stage is Power BI dashboard development and validation.

The investigation findings can inform the dashboard's investigation-priorities page, provided that descriptive interpretations and analytical limitations remain visible.

Phase F does not establish causal conclusions or exposure-adjusted risk estimates.