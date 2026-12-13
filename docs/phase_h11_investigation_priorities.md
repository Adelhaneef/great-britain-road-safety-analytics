# Phase H11 — Investigation Priorities

## 1. Objective

Construct the fourth and final core Power BI dashboard page to communicate recurring road configurations with substantial recorded KSI casualty burden and identify evidence required for further road-safety investigation.

The page translates descriptive analytical findings into structured investigation priorities without claiming causation or exposure-adjusted risk.

## 2. Report implementation

Report artifact:

`outputs/phase_h/road_safety_dashboard.pbix`

Report page:

`04 | Investigation Priorities`

The page contains:

- Four fixed shortlist and baseline KPI cards.
- Ranked ten-candidate investigation shortlist.
- Single-selection investigation candidate dropdown.
- Dynamic selected-candidate configuration heading.
- Four selected-candidate KPI indicators.
- Annual KSI casualty column chart.
- Annual evidence table.
- Four dynamic investigation interpretation panels.
- Fixed analytical interpretation and screening methodology notes.

The study period is fixed at 2023–2025.

## 3. Technical architecture

The implementation preserves:

- Five MySQL reporting views.
- Six original semantic-model tables.
- Two H10 field-parameter helper tables.
- Three active single-direction relationships.
- 43 existing permanent analytical DAX measures.
- Three previously completed dashboard pages.
- Existing report theme and PBIX Git exclusion policy.

No additional data sources, SQL views, relationships or permanent DAX measures were required during H11.

The investigation evidence subsystem consists of:

`InvestigationShortlist[candidate_id]` → `InvestigationAnnual[candidate_id]`

The relationship is active, one-to-many and single-direction.

This subsystem remains independent of the main collision and casualty analytical model.

## 4. Screening methodology

The original Phase F investigation methodology remains unchanged.

Road configurations are defined by the combination of:

- Road type.
- Posted speed limit.
- Recorded lighting conditions.

Eligibility requires at least 30 recorded casualties in each of the three study years.

Eligible configurations are ranked by:

1. Pooled KSI casualties descending.
2. Pooled total casualties descending.
3. Road type code ascending.
4. Speed limit ascending.
5. Lighting condition code ascending.

The ten highest-ranked eligible configurations form the fixed shortlist.

The eligibility threshold is not a statistical significance test. No composite risk score or exposure-adjusted ranking is introduced.

Original methodology commit: `4cb93b4`.

## 5. Fixed investigation KPIs

| Display metric | Existing DAX measure | Value |
|---|---|---:|
| Shortlisted configurations | Fixed Shortlist Candidate Count | 10 |
| Shortlisted KSI casualties | Fixed Shortlist KSI | 65,619 |
| Share of overall KSI | Shortlist KSI Coverage | 77.57% |
| Overall KSI share | Fixed Overall KSI Share | 21.74% |

Shortlist coverage is calculated as 65,619 divided by 84,592 overall recorded KSI casualties.

Overall KSI share is calculated as 84,592 divided by 389,132 overall recorded casualties.

These percentages have different denominators and analytical meanings.

Fixed KPI measures remove filter context to preserve the full-period evidence.

## 6. Ranked investigation shortlist

The shortlist uses the existing InvestigationShortlist reporting table and validated candidate measures.

| ID | Road type | Speed limit | Lighting | Collisions | Casualties | KSI | KSI share |
|---|---|---:|---|---:|---:|---:|---:|
| F-01 | Single carriageway | 30 | Daylight | 89,644 | 107,703 | 22,070 | 20.49% |
| F-02 | Single carriageway | 60 | Daylight | 24,780 | 36,567 | 10,671 | 29.18% |
| F-03 | Single carriageway | 30 | Lights lit | 29,335 | 36,404 | 9,090 | 24.97% |
| F-04 | Single carriageway | 20 | Daylight | 29,571 | 33,084 | 6,570 | 19.86% |
| F-05 | Single carriageway | 60 | No lighting | 8,370 | 12,642 | 3,934 | 31.12% |
| F-06 | Single carriageway | 40 | Daylight | 11,228 | 15,760 | 3,665 | 23.26% |
| F-07 | Dual carriageway | 70 | Daylight | 9,698 | 14,920 | 2,732 | 18.31% |
| F-08 | Single carriageway | 20 | Lights lit | 10,696 | 12,358 | 2,696 | 21.82% |
| F-09 | Single carriageway | 50 | Daylight | 5,924 | 8,900 | 2,357 | 26.48% |
| F-10 | Dual carriageway | 30 | Daylight | 8,290 | 10,461 | 1,834 | 17.53% |

The shortlist remains visible in full when the investigation candidate changes.

Ranking reflects absolute recorded KSI casualty burden rather than within-configuration KSI share.

## 7. Interactive candidate evidence

The investigation candidate slicer uses:

`InvestigationShortlist[candidate_id]`

The default selection is F-01.

The selected configuration and KPI indicators use:

- Selected Candidate.
- Candidate KSI Casualties.
- Candidate KSI Share.
- Candidate Recurrence Years.
- Candidate 2023-25 KSI Change.

The annual chart and table use:

- InvestigationAnnual[collision_year].
- Candidate Annual Casualties.
- Candidate Annual KSI.
- Candidate Annual KSI Share.

Annual count and percentage values remain separately identifiable.

All shortlisted candidates have three eligible years by construction.

## 8. Dynamic investigation interpretation

Four dynamic narrative panels retrieve candidate-specific evidence using the existing measures:

| Panel | Measure |
|---|---|
| Evidence Summary | Selected Evidence Summary |
| Investigation Hypothesis | Selected Investigation Hypothesis |
| Recommended Follow-up Evidence | Selected Follow-up Evidence |
| Data Quality and Limitations | Selected Data Quality Notes |

Narratives originate from the previously developed Phase F interpretation evidence and H2 reporting reference.

The measures return candidate-specific text rather than combining multiple candidate narratives.

The panels distinguish observed evidence, potential explanations, additional information required and analytical limitations.

## 9. Representative numerical controls

| Metric | F-01 | F-05 | F-10 |
|---|---:|---:|---:|
| Collisions | 89,644 | 8,370 | 8,290 |
| Casualties | 107,703 | 12,642 | 10,461 |
| KSI casualties | 22,070 | 3,934 | 1,834 |
| KSI share | 20.49% | 31.12% | 17.53% |
| Eligible years | 3 | 3 | 3 |
| 2023–2025 KSI change | +91 | +148 | -18 |
| KSI share change (pp) | +2.12 | +3.20 | +1.36 |

Default F-01 annual evidence:

| Year | Casualties | KSI | KSI share |
|---|---:|---:|---:|
| 2023 | 37,946 | 7,441 | 19.61% |
| 2024 | 35,093 | 7,097 | 20.22% |
| 2025 | 34,664 | 7,532 | 21.73% |

These controls originate from the established Phase F, H1 and H6 reconciliation evidence.

## 10. Visual interactions

The investigation candidate selector controls:

- Selected configuration heading.
- Selected candidate KPI indicators.
- Annual KSI chart.
- Annual evidence table.
- Dynamic interpretation panels.

The four fixed KPI cards and complete ranked shortlist remain independent of candidate selection.

Unnecessary cross-visual filtering is disabled.

No main-model Year slicer is included on this page.

Report-wide navigation and reset controls are deferred to H12.

## 11. Principal analytical findings

The ten shortlisted configurations account for 77.57% of recorded KSI casualties in the study period.

F-01 accounts for the largest recorded KSI burden, with 22,070 KSI casualties.

F-05 has a higher pooled recorded KSI share than F-01, demonstrating the distinction between absolute casualty burden and recorded severity composition.

F-04 recorded the largest absolute KSI increase between 2023 and 2025 among shortlisted configurations.

These results provide descriptive investigation priorities rather than proven intervention targets.

## 12. Analytical limitations

- STATS19 represents recorded police-reported personal injury collisions and associated casualties.
- No traffic-exposure denominator is available.
- KSI share measures recorded casualty severity composition rather than collision probability.
- Posted speed limits do not represent actual vehicle travel speeds.
- Investigation hypotheses require additional supporting evidence.
- Geographic identifiers, missing coordinates and exceptional records remain subject to the established data-quality decisions.
- Shortlist coverage does not represent predictive accuracy or potential casualty reductions.
- Reporting and severity-classification differences may affect comparisons.
- The screening methodology does not establish causation.

## 13. Functional validation

| Validation area | Result |
|---|---|
| Fixed KPI numerical controls | PASS |
| All ten shortlisted candidates visible | PASS |
| Candidate ranking and displayed values | PASS |
| Candidate selector functionality | PASS |
| Selected candidate KPI updates | PASS |
| Annual evidence updates | PASS |
| Dynamic narrative updates | PASS |
| Fixed KPI independence | PASS |
| Complete shortlist preservation | PASS |
| Essential visual interactions | PASS |
| Layout and readability | PASS |
| Default F-01 selection | PASS |

Functional results are based on user-confirmed successful operation and visual review of the completed dashboard.

The supplied final screenshot confirms the displayed fixed KPI values, complete shortlist and default F-01 numerical evidence.

Interactive behaviour was confirmed by the report developer rather than independently executed by the assistant.

## 14. Version control and completion

Implementation documentation:

`docs/phase_h11_investigation_priorities.md`

The generated PBIX remains excluded from Git under the existing repository policy.

All four core dashboard pages have now been implemented.

Repository closure requires a successful documentation commit.

Next phase: H12 — Report navigation, slicer coordination and reset controls.