# Phase H — Power BI dashboard blueprint

**Project:** Great Britain Road Safety Analytics (STATS19, 2023–2025)  
**Status:** H1.5 design specification — pending repository review and commit; implementation not started  
**Design date:** 30 November 2026  
**Database:** MySQL `road_analysis`  
**Repository destination:** `docs/phase_h_dashboard_blueprint.md`

## 1. Purpose, scope and stakeholders

Build a reproducible four-page Power BI report to communicate recorded collision and casualty patterns, severity composition, geographic recurrence and descriptive investigation priorities. Intended users: road-safety analysts, local authorities, transport planners and policymakers. The portfolio should demonstrate data preparation, relational modelling, SQL, independent validation, DAX and clear analytical communication.

Use the existing cleaned DfT STATS19 collision and casualty records for Great Britain, 1 January 2023–31 December 2025 inclusive, and the official data guide. The core report uses recorded severity, not adjusted severity. No vehicle, exposure, population or traffic-volume datasets are added. Two supplemental district-name definitions resolve a reference-data gap only. No predictive model, causal claims, live refresh service, boundary harmonisation, mapping or additional demographics are required in the core scope.

Counts describe recorded collisions/casualties, not all actual incidents. KSI means killed or seriously injured casualties (recorded casualty severity 1 or 2). Severity share is conditional on recorded casualties, not collision probability or exposure-adjusted risk. Posted speed limit is not actual travel speed. A district-level ranking is not a road-segment hotspot analysis. Reporting and severity classification changes may affect comparability; interpret three-year changes descriptively. Review source release status and the existing severity guidance before publication; do not assert final/provisional status without the source manifest.

## 2. Evidence and project continuity

Phases A–G established the environment, source audit, Python cleaning, MySQL analytical tables, SQL analysis, Phase F screening and independent Excel validation. Phase G completion was recorded in commit `1fc9b7a`. H1 inspections confirmed the live analytical schema, keys, record counts and category distributions; the additional Phase H grouping was tested in SQL at pooled and annual grains. Earlier Phase E3 and Phase G artifacts are preserved. The earlier interpretation-document correction commit has not been reverified in this chat.

Reference material (repository-relative):

- `docs/source_documents/road_safety_data_guide.xlsx`, sheets `2024_code_list` and `2011_to_2024_conversion`.
- `docs/source_documents/severity_adjustment_guidance.docx`, `docs/source_documents/understanding_historical_road_safety_data.docx`, source manifest and Phase B notes.
- `docs/cleaning_rules.md`, `docs/row_count_log.csv`, `docs/phase_d_validation_report.md`, `sql/phase_d_schema.sql`.
- `docs/phase_e2_executive_overview.md`, `sql/phase_e_executive_overview.sql`, `sql/phase_e_road_users.sql`, `docs/phase_e4_temporal_road_conditions.md`, `sql/phase_e_temporal_road_conditions.sql`, `docs/phase_e5_geography.md`, `sql/phase_e_geography.sql`, `docs/phase_e6_investigation_priorities.md`.
- `docs/phase_f_screening_methodology.md` (methodology commit `4cb93b4`), `sql/phase_f_investigation_shortlist.sql`, `docs/phase_f_shortlist_validation.md`, `docs/phase_f_interpretation.md`, `docs/phase_f_final_validation.md`, `docs/phase_f_finding_cards/F-01.md` through `F-10.md`.
- `docs/phase_g_validation_report.md`, `sql/phase_g_excel_reconciliation.sql`, `outputs/phase_g/road_safety_excel_validation.xlsx`.
- H1 SQL/Python outputs supplied during design; their numerical controls are captured in this blueprint. The revised road-user grouping is SQL-validated, not independently Excel-validated by Phase G.

Official source: https://www.gov.uk/government/statistical-data-sets/road-safety-open-data

## 3. Architecture and data model

Data flow: preserved source CSVs → validated Python-cleaned CSVs → MySQL staging → analytical tables → curated MySQL reporting views → Power BI Import → semantic model and DAX → report pages. Excel provides independent checks where previously established. Do not import staging tables or overwrite analytical data. Use a read-only reporting connection (no credentials in Git); separate authorised setup account for view/reference creation. Import mode is the design choice for the bounded dataset and 16 GB Windows laptop. No DirectQuery or cloud gateway required for the local deliverable.

| MySQL source / planned view | Power BI table | Grain | Expected rows |
|---|---|---|---:|
| `vw_pbi_collisions` | FactCollisions | collision | 306,710 |
| `vw_pbi_casualties` | FactCasualties | casualty | 389,132 |
| DAX calendar | DimDate | calendar day | 1,096 |
| `vw_pbi_district_recurrence` | DistrictRecurrence | recorded district code | 353 |
| `vw_pbi_investigation_shortlist` | InvestigationShortlist | candidate | 10 |
| `vw_pbi_investigation_annual` | InvestigationAnnual | candidate-year | 30 |

A unique-key district reference lookup is maintained in MySQL, not imported as an extra core model table. The shortlist interpretation reference is merged into InvestigationShortlist, not an extra model relationship. A field parameter or measure table may be generated in Power BI as a UI helper, not a new fact table. View names above supersede earlier tentative shorter names.

Active relationships (single direction, left to right):

```mermaid
flowchart LR
    D[DimDate] -->|Date 1 to many| C[FactCollisions]
    C -->|collision_index 1 to many| A[FactCasualties]
    S[InvestigationShortlist] -->|candidate_id 1 to many| Y[InvestigationAnnual]
    R[DistrictRecurrence - disconnected]
```

No direct DimDate–FactCasualties link, no many-to-many or bidirectional relationships, no links from fixed evidence to main facts. Collision PK `collision_index` is unique text; casualty composite PK `(collision_index, casualty_reference)` is unique but the relationship uses collision_index alone. Verify all casualties match a collision, no collisions lack casualties, and source years match. Disable auto date/time and mark DimDate using Date. Treat numerical category codes as categorical (Do not summarize); hide technical fields from report consumers where appropriate. Preserve original IDs and code values for audit. This is a fact-to-fact hierarchy with a date dimension, not a pure star schema.

## 4. Reporting schema contract

Types below are Power BI logical types: text, whole number, date, decimal (ratio). Implementation must confirm exact MySQL output aliases and data types, and check row preservation. Use explicit columns, not SELECT * in production views. Unexpected codes or failed joins must be visible as unmapped and fail reconciliation, not silently dropped. Use unique reference keys and left joins for label enrichment.

### 4.1 FactCollisions — 18 columns

| Field | Type | Definition |
|---|---|---|
| collision_index | Text | Original unique identifier |
| collision_year | Whole | Original year; reconciliation |
| date | Date | Original date; DimDate key |
| day_of_week | Whole | Original Sunday=1 to Saturday=7 code |
| collision_severity | Whole | Original severity code |
| road_type | Whole | Original road-type code |
| speed_limit | Whole | Original posted speed limit code |
| light_conditions | Whole | Original lighting code |
| local_authority_ons_district | Text | Original recorded district code |
| collision_hour | Whole | HOUR(time), 0–23 |
| collision_hour_label | Text | HH:00–HH:59, sorted by collision_hour |
| collision_severity_label | Text | Fatal, Serious, Slight |
| road_type_label | Text | Verified label |
| speed_limit_label | Text | e.g. 30 mph; exceptional value explicitly labelled |
| speed_limit_sort | Whole | 20–70 numerically; exceptional -1 last (e.g. 999) |
| light_conditions_label | Text | Verified label |
| district_name | Text | Verified official/supplemental name |
| district_display_label | Text | Name (code) for each code; unique |

Time is used to derive hour in SQL but not imported. Coordinates and source quality fields remain in MySQL for candidate quality summaries. Number of casualties is not the source of casualty KPI; count casualty rows. Exclude unused road class, weather, junction, vehicle and adjusted-severity fields. Weekday displays from DimDate, not the raw code; the two agree on every collision.

### 4.2 FactCasualties — 8 columns

| Field | Type | Definition |
|---|---|---|
| collision_index | Text | Collision relationship key |
| casualty_reference | Whole | Within-collision casualty identifier |
| collision_year | Whole | Source year; reconciliation |
| casualty_severity | Whole | Recorded severity code |
| casualty_type | Whole | Original casualty-type code |
| casualty_severity_label | Text | Verified label |
| casualty_type_label | Text | Verified individual description |
| road_user_group | Text | Revised H1 classification, section 5 |

No duplicated collision attributes; the active relationship supplies collision context. Age, sex, deprivation and other unused fields stay in MySQL.

### 4.3 DimDate — 11 columns

| Field | Type | Rule |
|---|---|---|
| Date | Date | Every day 2023-01-01 through 2025-12-31 |
| Year | Whole | Calendar year |
| Quarter | Text | Q1–Q4 |
| QuarterNumber | Whole | 1–4 |
| Month | Text | English full name |
| MonthShort | Text | English abbreviated name |
| MonthNumber | Whole | 1–12 |
| YearMonth | Text | e.g. Jun 2025 |
| YearMonthSort | Whole | YYYYMM |
| DayOfWeek | Text | English weekday |
| DayOfWeekNumber | Whole | Monday=1 through Sunday=7 |

Create with DAX CALENDAR and ADDCOLUMNS in H4; explicit English labels, sort Month and MonthShort by MonthNumber, YearMonth by YearMonthSort, Quarter by QuarterNumber and DayOfWeek by DayOfWeekNumber. Unique contiguous nonblank dates; 365, 366, 365 days. All recorded collision dates match the calendar. Full study period includes leap day 2024-02-29.

### 4.4 DistrictRecurrence — 13 columns

| Field | Type | Rule |
|---|---|---|
| district_code | Text | Unique recorded identifier |
| district_name | Text | Reference name |
| district_display_label | Text | Name (code) |
| total_collisions | Whole | 2023–2025 recorded collision count |
| total_casualties | Whole | 2023–2025 casualty count |
| total_ksi | Whole | 2023–2025 KSI count |
| ksi_2023 / ksi_2024 / ksi_2025 | Whole (3 fields) | Annual KSI; blank if no district record that year |
| rank_2023 / rank_2024 / rank_2025 | Whole (3 fields) | Annual rank; blank if not present |
| years_in_top_20 | Whole | 0–3 annual appearances |

Aggregate casualties by collision before joining to collisions. Aggregate by year and district; ROW_NUMBER partition by collision_year, ordered by KSI DESC, district code ASC. Then pivot to a single record per observed code. Retain all 353 codes including zero appearances. Fixed full-period evidence; main date and geography filters must not alter this ranking. Absent district-year is not the same as an observed zero KSI year.

### 4.5 InvestigationShortlist — 18 base fields plus interpretation

| Field | Type | Rule |
|---|---|---|
| candidate_id | Text | F-01 through F-10; unique |
| screening_rank | Whole | Original deterministic rank |
| road_type | Whole | Original code |
| road_type_label | Text | Verified label |
| speed_limit | Whole | Original code |
| light_conditions | Whole | Original code |
| light_conditions_label | Text | Verified label |
| candidate_display_label | Text | Readable road type / speed / light combination |
| total_collisions | Whole | Three-year collision count |
| total_casualties | Whole | Three-year casualty count |
| ksi_casualties | Whole | Three-year KSI count |
| ksi_share | Decimal | KSI / total casualties, fraction not percent points |
| recurrence_years | Whole | Years with at least 30 casualties (all 3) |
| missing_coordinates | Whole | Collisions with missing coordinate pair components |
| outside_approximate_bounds | Whole | Nonmissing coordinates outside project bounds |
| heathrow_records | Whole | Collisions with EHEATHROW |
| distinct_district_codes | Whole | Distinct recorded codes, not harmonised districts |
| exposure_status | Text | Not exposure-adjusted |

Interpretation merge: proposed additional text fields `evidence_summary`, `investigation_hypothesis`, `follow_up_evidence`, `data_quality_notes` (implementation design choice, review against all ten final cards before creation). A version-controlled reference CSV should contain candidate_id and the three original configuration codes, plus these four fields. Validate exact one-to-one coverage and code matches before merging; fail if rank/identity changes. No outdated pending placeholder. Hypotheses must remain hypotheses, not asserted causes. Quality notes reflect completed audits and updated Heathrow classification. Candidate label sorted by rank.

### 4.6 InvestigationAnnual — 5 columns

| Field | Type | Rule |
|---|---|---|
| candidate_id | Text | Parent candidate key |
| collision_year | Whole | 2023, 2024, 2025 |
| total_casualties | Whole | Annual casualty count |
| ksi_casualties | Whole | Annual KSI count |
| ksi_share | Decimal | Annual KSI / casualties |

Unique `(candidate_id, collision_year)`; 3 rows per candidate. Derive from the same shortlist codes, not independently hardcoded IDs. Aggregate ratios from summed counts, not the mean of annual shares.

## 5. Category definitions and mapping decisions

Use the existing 2024 code list as authority (severity rows 61–63 and 1712–1714; weekday 73–79; road type 1268–1275; speed 1276–1278; light 1340–1345; casualty type 1761–1792). Observed codes only are listed below; unobserved official codes need not appear in the current report. Do not alter raw codes.

| Field | Observed code : reporting label |
|---|---|
| Both severity fields | 1 Fatal; 2 Serious; 3 Slight |
| Day of week | 1 Sunday; 2 Monday; 3 Tuesday; 4 Wednesday; 5 Thursday; 6 Friday; 7 Saturday |
| Road type | 1 Roundabout; 2 One way street; 3 Dual carriageway; 6 Single carriageway; 7 Slip road; 9 Unknown |
| Speed limit | 20, 30, 40, 50, 60, 70 (mph); -1 Data missing or out of range |
| Light conditions | 1 Daylight; 4 Darkness - lights lit; 5 Darkness - lights unlit; 6 Darkness - no lighting; 7 Darkness - lighting unknown; -1 Data missing or out of range |

Casualty-type definitions and revised reporting groups (full individual descriptions retained here; shorter labels may be used in visuals without changing meaning):

| Code | Individual description | Road-user group | Count |
|---:|---|---|---:|
| -1 | Data missing or out of range | Other or unknown | 32 |
| 0 | Pedestrian | Pedestrians | 58,417 |
| 1 | Cyclist | Cyclists | 45,590 |
| 2 | Motorcycle 50cc and under rider or passenger | Motorcyclists | 2,361 |
| 3 | Motorcycle 125cc and under rider or passenger | Motorcyclists | 24,730 |
| 4 | Motorcycle over 125cc and up to 500cc rider or passenger | Motorcyclists | 5,386 |
| 5 | Motorcycle over 500cc rider or passenger | Motorcyclists | 13,677 |
| 8 | Taxi/Private hire car occupant | Taxi / private hire occupants | 4,619 |
| 9 | Car occupant | Car occupants | 205,444 |
| 10 | Minibus (8–16 passenger seats) occupant | Bus, coach and minibus occupants | 605 |
| 11 | Bus or coach occupant (17 or more passenger seats) | Bus, coach and minibus occupants | 6,669 |
| 16 | Horse rider | Other specified road users | 188 |
| 17 | Agricultural vehicle occupant | Other specified road users | 214 |
| 18 | Tram occupant | Other specified road users | 23 |
| 19 | Van / Goods vehicle (3.5 tonnes mgw or under) occupant | Goods vehicle occupants | 11,231 |
| 20 | Goods vehicle (over 3.5t and under 7.5t) occupant | Goods vehicle occupants | 593 |
| 21 | Goods vehicle (7.5 tonnes mgw and over) occupant | Goods vehicle occupants | 1,267 |
| 22 | Mobility scooter rider | Mobility scooter riders | 804 |
| 23 | Electric motorcycle rider or passenger | Motorcyclists | 1,113 |
| 33 | Personal Powered Transporter rider | Personal powered transporters | 3,463 |
| 90 | Other vehicle occupant | Other or unknown | 1,254 |
| 97 | Motorcycle - unknown cc rider or passenger | Motorcyclists | 1,118 |
| 98 | Goods vehicle (unknown weight) occupant | Goods vehicle occupants | 304 |
| 99 | Unknown vehicle type (self rep only) | Other or unknown | 30 |

The guide repeats code 23 for Personal Powered Transporter at row 1779; conversion row 54 explicitly identifies code 33 for PPT rider. Preserve Phase G interpretation (23 electric motorcycle, 33 PPT, 90 other occupant), not a blanket conversion of code 90. Do not equate all PPT records with e-scooters. Phase E3 grouped 23 and 33 into Classification review; H1 deliberately revises the grouping to Motorcyclists and Personal powered transporters respectively. All other memberships remain unchanged. The new pooled 11 groups and 33 group-years reconcile in SQL. Prior E3/Excel documents are historical, not overwritten. Include this classification note on Page 2 or its methodology tooltip.

### 5.1 Geographic mapping

Guide contains 423 district definition rows, 422 unique codes. E09000001 repeats with identical label City of London; deduplicate safely. Observed 353 codes, 351 unambiguous matches covering 305,508 collisions (99.6081%); two unmatched codes cover 1,202 collisions. EHEATHROW is officially labelled London Airport (Heathrow), 82 collisions; nonstandard format, not an unidentified district. Preserve the special code.

Supplement only E08000038 (Barnsley, 364 collisions) and E08000039 (Sheffield, 838), per April 2025 official geographic reference identified in H1. The prior codes are E08000016 and E08000019 respectively. Record the official source and retrieval details in the H2 mapping artifact; verify the exact supplemental reference when implementing. Reference identified previously: April 2025 Local Authority District to LAU1/ITL lookup, data.gov.uk / ONS.

| Code | 2023 | 2024 | 2025 |
|---|---:|---:|---:|
| E08000016 Barnsley | 371 | 399 | absent |
| E08000038 Barnsley | absent | absent | 364 |
| E08000019 Sheffield | 820 | 766 | absent |
| E08000039 Sheffield | absent | absent | 838 |

New codes occur on records dated 2025-01-01 through 2025-12-31. This is observed dataset assignment, not evidence that the administrative change occurred on 1 January. Do not combine old/new codes; boundaries changed and recurrence is by recorded code. Always display name plus code; do not use district_name alone to group. Expect 100% mapping coverage after implementation, not yet verified. Retain no ambiguous keys; verify names and key uniqueness before any join. Do not drop records with exceptional codes or missing coordinates.

## 6. Metric contract and filter behaviour

DAX expressions are implementation specifications, not tested measures. Table and field names follow section 4; use explicit measures and hide implicit sums of identifiers or ratios. All count measures use whole numbers; shares use fractional values formatted as percentages (usually 2 decimals); percentage-point changes use signed numeric pp format, not percent growth. Zero denominator yields BLANK. For filtered selections with no records, use zero for counts when appropriate, blank for undefined shares.

| Measure | Definition / intended DAX logic |
|---|---|
| Total Collisions | DISTINCTCOUNT(FactCollisions[collision_index]) |
| Total Casualties | COUNTROWS(FactCasualties) |
| Fatal Collisions / Serious Collisions / Slight Collisions | Count collisions filtered to respective collision severity 1/2/3 |
| Fatal Casualties / Serious Casualties / Slight Casualties | Count casualty rows filtered to respective casualty severity 1/2/3 |
| KSI Casualties | Count casualty rows with casualty severity in {1,2}; distinguish from severe collisions |
| KSI Share | KSI / all casualty severities in applicable nonseverity context; clear casualty severity code and label from both numerator and denominator so severity-only filters cannot produce an artificial 100% |
| Casualty Severity Share | Casualties in current severity category / casualties across all severity categories, preserving other filters |
| Contribution to KSI | Current group's KSI / KSI across all road-user groups within applicable date and collision context; remove road_user_group filter (and individual casualty-type code/label if exposed as a road-user filter); clear casualty severity filters consistently |
| Calendar Days | COUNTROWS(DimDate) within selected date context |
| Average Daily Collisions | Total Collisions / Calendar Days; road/district filters do not reduce calendar denominator |
| Prior-Year Count | Same measure for the preceding year using DimDate; no 2022 data |
| YoY Change | (current - prior) / prior; show only for single study year with prior year available; blank for 2023 and multi-year totals |
| KSI Share Change (pp) | 100 × (current share - prior share), same comparable period; blank without prior |
| Candidate KSI Share | SUM(shortlist KSI) / SUM(shortlist casualties), or annual equivalent; never average stored shares |
| Candidate 2023–25 Share Change (pp) | Phase F convention: subtract two displayed two-decimal percentage values; preserve historical audit |
| Shortlist KSI Coverage | 65,619 / 84,592 for fixed full shortlist and study period, independent of candidate selection; clearly label scope |

Use KEEPFILTERS or explicit removal of severity filters as appropriate: severity-count measures must honour their documented context, while composition and contribution measures intentionally ignore the specified severity filters. No global casualty severity slicer planned. Test code and label filters separately. Collision-level severity filters still filter linked casualties; this is not equivalent to filtering casualty severity. Selecting a casualty group cannot reverse-filter FactCollisions; do not present ordinary Total Collisions as collisions involving that group. If later required, define a distinct casualty collision ID count separately. No exposure-adjusted rates; calendar-day averages are counts per day, not risk.

## 7. Report design system

Working canvas: 1440 × 900, 24 px margins, 16 px gaps. Font Segoe UI; titles 24–28, visual headings 13–16, body 11–12, KPI values 28–36 (Power BI font settings adjusted visually). Main background #F5F7FA; visual cards #FFFFFF; primary navy #163E56; primary text #243447; secondary #64748B; grid #E2E8F0. Severity colours: Fatal #B73E45, Serious #D99A38, Slight #799DB3. Use navy for counts and amber for KSI shares when paired; use consistent severity order and labels. Avoid relying on colour alone, use descriptive titles, tooltips, sufficient contrast, readable axes, no 3D charts. Verify accessibility at actual screen size. Standardize number separators, decimal precision, units and date labels. Include period and recorded/not exposure-adjusted context, fixed-evidence badges as plain text labels. Use built-in visuals where possible, minimal custom visuals.

Layouts below are working specifications; sizes and arrangement may be refined after rendering without altering analytical scope. No mockups imply finished report.

## 8. Dashboard pages

### 8.1 Page 1 — Executive Overview

Question: How did recorded collision and casualty burden and severity composition change across 2023–2025?

| Visual / region | Fields and measures | Behaviour |
|---|---|---|
| Header + year slicer | DimDate[Year] | Default all years; clear filters available |
| Five KPI cards | Total Collisions, Total Casualties, Fatal Casualties, KSI Casualties, KSI Share | Respond to year selection |
| Annual burden trend | Year; collisions and casualties (clearly labelled series) | Calendar order; use separate panels if scales impair clarity |
| 100% stacked columns | Year, casualty severity label, Total Casualties | Show fatal/serious/slight composition; counts in tooltip |
| Annual reconciliation matrix | Year, collisions, casualties, fatal, serious, slight, KSI, KSI share, YoY changes | Total row sums counts, recomputes shares; YoY blank for 2023 / grand total |
| Interpretation note | Counts vs shares, recorded severity | Concise source and caveat |

Layout: header/slicer, KPI row, two central charts, lower full-width matrix and footer. Key comparison: total casualties fell across the period while KSI rose in 2025; describe without causal inference.

### 8.2 Page 2 — Severity and Road Users

Question: Which road-user groups account for recorded KSI burden, and how does within-group severity composition differ?

| Visual / region | Fields and measures | Behaviour |
|---|---|---|
| Year + group slicers | DimDate[Year], FactCasualties[road_user_group] | Default all; apply only to relevant casualty visuals |
| Horizontal bar | Road-user group, KSI Casualties | Descending count; tooltip total casualties and share |
| Horizontal bar | Road-user group, KSI Share | Percent axis; tooltip denominator and count; align order to burden chart where practical |
| Matrix | Group, total casualties, fatal, serious, slight, KSI, KSI share, contribution to KSI | Recompute totals; denominator visible; sort by KSI by default |
| Annual comparison | Year and KSI/share for selected group(s), using matrix or compact trend if space permits | Annual controls in Appendix A; no automatic risk ranking |
| Methodology note | Revised grouping and small-group caution | Code 23/33 decisions and no exposure denominator |

Layout: header/slicers, two side-by-side charts, full-width matrix, note. Retain all 11 groups, including small and exceptional groups. Show count/share together; do not impose an arbitrary sample cutoff. Car occupants lead KSI count; motorcyclists have substantial burden and elevated share; PPT is separately identifiable. These are descriptive findings.

### 8.3 Page 3 — Geography and Recurrence (includes temporal and road context)

Question: When and in what recorded contexts do collisions and KSI concentrate, and which district codes recur in annual highest-KSI rankings?

| Visual / region | Fields and measures | Behaviour |
|---|---|---|
| Year slicer | DimDate[Year] | Applies to dynamic main-model visuals only |
| Monthly normalisation | Month, Average Daily Collisions | Jan–Dec order; tooltip count and calendar days |
| Weekday chart | DimDate[DayOfWeek], Total Collisions; KSI/share tooltip | Monday-first |
| Hour chart | collision_hour_label, Total Collisions; KSI/share tooltip | 00–23 order |
| Road-context explorer | Field parameter: road type, speed limit, light conditions; measure choice KSI count / KSI share (or collision count as needed) | Clearly display metric and units; tooltip collisions, casualties, KSI and denominator |
| Dynamic district ranking | district_display_label, KSI Casualties; top 10 by current filtered KSI | Dynamic rank; deterministic tie handling if needed; tooltip total counts/share |
| Fixed recurrence table | DistrictRecurrence label, rank_2023/24/25, years_in_top_20, total_ksi | Default recurring codes (3 years), optional local recurrence filter 0–3; never affected by main year selection |

Layout: top header and compact controls; upper row of temporal charts; lower road context and district ranking; fixed recurrence panel explicitly labelled 2023–2025. Use compact tables/tooltips and test legibility; if necessary relocate supporting details to tooltips, not a fifth core page. No map required; no invented point hotspots. Geographic ranking is by recorded code; explain boundaries and Heathrow.

### 8.4 Page 4 — Investigation Priorities

Question: Which repeatedly observed road configurations have the greatest recorded KSI burden, and what evidence should be reviewed next?

Screening fixed to Phase F methodology commit `4cb93b4`: group by road_type × speed_limit × light_conditions; retain all categories including exceptional codes during screening; require ≥30 recorded casualties in EACH year; rank eligible groups by three-year KSI DESC, casualties DESC, road_type ASC, speed_limit ASC, light_conditions ASC; ROW_NUMBER top 10. No weighting, composite risk score or new screening logic. Phase E6 remains exploratory context, not the ranked shortlist. The threshold is eligibility, not a significance test. No exposure adjustment; earlier exploratory results were known before Phase F methodology commit.

| Visual / region | Fields and measures | Behaviour |
|---|---|---|
| Header + fixed KPIs | 10 candidates; shortlist KSI coverage; study period; overall KSI baseline 21.74% | Unchanged by main slicers; full shortlist figures remain fixed |
| Ranked selection matrix | Candidate ID, configuration, collision/casualty/KSI counts, share | Rank 1–10; count data bars optional; candidate selector single-select or clear state |
| Selected candidate evidence | Candidate label, counts, share, recurrence | Selection filters through candidate_id only |
| Annual chart + compact table | InvestigationAnnual year, KSI counts, total casualties, share | 3 years, selected candidate; full-year order; separate count and share scales |
| Interpretation panel | evidence summary, hypothesis, follow-up evidence, quality indicators, exposure status | Show only selected candidate narrative; clear/multiple selection prompts selection rather than concatenating narratives |
| Methodology footer | Eligibility, ranking, fixed-period note, exposure/reporting caveat | Always visible or tooltip plus concise on-page note |

Layout: header, fixed KPI strip, left rank matrix, right selected evidence chart/table, lower narrative. Do not create redundant ranked charts. Use an explicit single-candidate slicer with default F-01 or validated equivalent; ensure all ten ranks remain accessible (disable inappropriate filtering of selection list). Fixed evidence not driven by main date/district slicers. F-01 has largest pooled KSI burden; F-05 highest 2025 share among shortlist; F-04 largest 2023–25 KSI increase. All ten show higher displayed share in 2025 than 2023, even though F-03 and F-10 counts declined. These are selected patterns, not proof of risk.

## 9. Interactions, navigation and QA

Provide consistent page navigation and reset controls (bookmarks tested to restore defaults). Year slicers may sync across Pages 1–3 only; never across Page 4. Page 3 recurrence remains disconnected. Set visual interactions deliberately: year/group filters casualty charts; year/road context filters collision and linked casualty charts; casualty-only filters do not change ordinary collision counts; candidate selector affects candidate detail and annual evidence but not fixed full-shortlist KPI. Check interactions rather than relying on defaults. Use report-page tooltips for denominator, period, and definition where useful. Avoid misleading cross-highlights; test selected and cleared states. Title dynamic visuals to reflect metric and context; distinguish fixed evidence.

Acceptance tests:

| Test | Pass criterion |
|---|---|
| MySQL views and import | Exactly expected grain, columns, counts, keys; no null/orphan keys, no unexpected unmapped categories; lookup join does not inflate or drop records |
| Calendar | 1,096 unique days, all collisions matched, leap day exists; February 2024 denominator 29; all-February denominator 85 |
| Main totals and annual measures | Appendix A exact counts and percentages to 2 decimals; totals weighted from counts |
| Group and type checks | 24 types, 11 groups, 33 group-years; match Appendix A; no unmapped; note revised vs historical classification |
| Temporal and road contexts | All category totals reconcile; compare Appendix A and Phase E4, no missing times or weekday mismatch |
| Geographic lookup | 353 observed codes all matched, one lookup key per code, original codes separate, EHEATHROW 82; expected 100% after supplement |
| Geographic recurrence | 353 rows; 16/4/4/329 distribution for 3/2/1/0 years; 20 annual top positions each; fixed under main filters |
| Investigation | 10 candidates, 30 annual rows, all meet eligibility, exact triples and ranks, annual sums and shares match Appendix B, correct quality indicators and 10 validated narratives |
| Year selection 2025 | 101,525 collisions, 127,883 casualties, 29,296 KSI; fixed evidence unchanged |
| Year/group selection Motorcyclists 2025 | 15,447 casualties, 6,002 KSI, 38.86% share; no unintended reverse collision filtering |
| Road context 60 mph | 38,147 collisions, 16,106 KSI, 28.69% recorded KSI share in full period (compare source SQL) |
| District Birmingham | 6,802 collisions, 9,044 casualties, 1,505 KSI, 16.64% share in full period |
| Candidate F-05 | 12,642 casualties, 3,934 KSI, 31.12%; annual KSI 1,272/1,242/1,420 |
| Severity denominator | Code or label severity filter must not turn KSI composition into an artificial 100%; contribution denominator all groups in same applicable context |
| YoY | 2023 and multi-year total blank; 2024/25 comparable annual change; no extrapolation |
| Clear/reset | Restore all main totals and intended fixed-evidence defaults |
| Presentation | Legible at desktop report size; consistent colours, sort, units, captions, navigation; no clipped labels or unqualified risk claims |

For H6 compare the DAX results to the exact SQL controls, prior Python counts and relevant Excel controls. The new road-user grouping has SQL controls; if new independent Excel verification is added, document it as a new check, not a Phase G result. Reconcile all values before publication. Document actual failures, corrections and re-test evidence. Do not claim pass for unimplemented tests.

## 10. Implementation sequence and deliverables

| Step | Deliverable / completion gate |
|---|---|
| H1.5 | This blueprint saved locally and reviewed |
| H1.6 | Verify file, numbers, scope, Git diff and commit; clean working tree or explicitly explain unrelated changes |
| H2 | Version-controlled MySQL lookup generation, five reporting views, reference interpretations, read-only validation SQL and validation evidence; grant reporting access safely |
| H3 | Import five views into Power BI Desktop; verify types, rows and source; no credentials embedded in repository |
| H4 | Create DimDate, relationships, sort columns, visibility settings, and test filtering |
| H5 | Reusable DAX measures and documented definitions |
| H6 | Full numerical reconciliation; resolve mismatches |
| H7 | Theme and consistent visual/layout standards |
| H8–H11 | Build and validate Pages 1–4 sequentially |
| H12 | Navigation, reset, slicers, tooltips, interactions |
| H13 | Final QA and reconciliation under representative filter states |
| H14 | Portfolio documentation, README, screenshots and safe distribution of report; verify refresh instructions and source attribution |

Exact H2 onward implementation filenames and commands will be set at their checkpoints. Proposed report location `outputs/phase_h/road_safety_dashboard.pbix`; confirm Git policy and file size before staging any binary. Prefer tracked SQL, DAX documentation, reference mapping and validation docs; do not commit `.env`, credentials, unnecessary raw/processed data or large generated files. Consider sanitized PBIX or screenshots and reproduction instructions depending on file size and sharing needs. Publishing to Power BI Service is optional and not required for the core portfolio. Keep optional map, demographics, exposure denominators and historical geography harmonisation outside the core build.

## Appendix A — Main reconciliation controls

### A.1 Executive annual controls

| Year | Collisions | Fatal collisions | Serious collisions | Slight collisions | Casualties | Fatal | Serious | Slight | KSI | KSI share |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023 | 104258 | 1522 | 23438 | 79298 | 132977 | 1624 | 26030 | 105323 | 27654 | 20.80% |
| 2024 | 100927 | 1502 | 23567 | 75858 | 128272 | 1602 | 26040 | 100630 | 27642 | 21.55% |
| 2025 | 101525 | 1453 | 25191 | 74881 | 127883 | 1538 | 27758 | 98587 | 29296 | 22.91% |
| Total | 306710 | 4477 | 72196 | 230037 | 389132 | 4764 | 79828 | 304540 | 84592 | 21.74% |

YoY collision changes: 2024 −3.19%, 2025 +0.59%; casualties −3.54%, −0.30%; KSI −0.04%, +5.98%. Full calendar 365/366/365 days. Every date has recorded collisions; no null dates, times, year or weekday mismatches, invalid clock times or missing district codes. Min/max time 00:00:00/23:59:00. Main source coordinate exception: 14 incomplete coordinates (not removed).

### A.2 Road-user controls (revised grouping)

Pooled counts; all shares and contributions are recalculated from the supplied integer controls.

| Group | Casualties | Fatal | Serious | Slight | KSI | KSI share % | Contribution % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Car occupants | 205444 | 2018 | 30041 | 173385 | 32059 | 15.60 | 37.90 |
| Pedestrians | 58417 | 1178 | 17048 | 40191 | 18226 | 31.20 | 21.55 |
| Motorcyclists | 48385 | 1041 | 15910 | 31434 | 16951 | 35.03 | 20.04 |
| Cyclists | 45590 | 248 | 11441 | 33901 | 11689 | 25.64 | 13.82 |
| Goods vehicle occupants | 13395 | 145 | 2037 | 11213 | 2182 | 16.29 | 2.58 |
| Personal powered transporters | 3463 | 21 | 1096 | 2346 | 1117 | 32.26 | 1.32 |
| Bus, coach and minibus occupants | 7274 | 15 | 1044 | 6215 | 1059 | 14.56 | 1.25 |
| Taxi / private hire occupants | 4619 | 25 | 493 | 4101 | 518 | 11.21 | 0.61 |
| Other or unknown | 1316 | 25 | 391 | 900 | 416 | 31.61 | 0.49 |
| Mobility scooter riders | 804 | 38 | 188 | 578 | 226 | 28.11 | 0.27 |
| Other specified road users | 425 | 10 | 139 | 276 | 149 | 35.06 | 0.18 |

Annual controls (33 rows):

| Year | Group | Casualties | Fatal | Serious | Slight | KSI | KSI share % | Annual contribution % |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023 | Car occupants | 71145 | 717 | 9839 | 60589 | 10556 | 14.84 | 38.17 |
| 2023 | Pedestrians | 19263 | 405 | 5712 | 13146 | 6117 | 31.76 | 22.12 |
| 2023 | Motorcyclists | 16978 | 315 | 5142 | 11521 | 5457 | 32.14 | 19.73 |
| 2023 | Cyclists | 14999 | 87 | 3641 | 11271 | 3728 | 24.85 | 13.48 |
| 2023 | Goods vehicle occupants | 4568 | 53 | 651 | 3864 | 704 | 15.41 | 2.55 |
| 2023 | Personal powered transporters | 1117 | 6 | 315 | 796 | 321 | 28.74 | 1.16 |
| 2023 | Bus, coach and minibus occupants | 2550 | 4 | 353 | 2193 | 357 | 14.00 | 1.29 |
| 2023 | Taxi / private hire occupants | 1530 | 8 | 152 | 1370 | 160 | 10.46 | 0.58 |
| 2023 | Other or unknown | 443 | 11 | 123 | 309 | 134 | 30.25 | 0.48 |
| 2023 | Mobility scooter riders | 263 | 16 | 54 | 193 | 70 | 26.62 | 0.25 |
| 2023 | Other specified road users | 121 | 2 | 48 | 71 | 50 | 41.32 | 0.18 |
| 2024 | Car occupants | 68378 | 682 | 10012 | 57684 | 10694 | 15.64 | 38.69 |
| 2024 | Pedestrians | 19176 | 409 | 5505 | 13262 | 5914 | 30.84 | 21.39 |
| 2024 | Motorcyclists | 15960 | 340 | 5152 | 10468 | 5492 | 34.41 | 19.87 |
| 2024 | Cyclists | 14549 | 82 | 3576 | 10891 | 3658 | 25.14 | 13.23 |
| 2024 | Goods vehicle occupants | 4179 | 49 | 660 | 3470 | 709 | 16.97 | 2.56 |
| 2024 | Personal powered transporters | 1119 | 5 | 349 | 765 | 354 | 31.64 | 1.28 |
| 2024 | Bus, coach and minibus occupants | 2455 | 3 | 338 | 2114 | 341 | 13.89 | 1.23 |
| 2024 | Taxi / private hire occupants | 1490 | 10 | 174 | 1306 | 184 | 12.35 | 0.67 |
| 2024 | Other or unknown | 551 | 7 | 159 | 385 | 166 | 30.13 | 0.60 |
| 2024 | Mobility scooter riders | 270 | 12 | 65 | 193 | 77 | 28.52 | 0.28 |
| 2024 | Other specified road users | 145 | 3 | 50 | 92 | 53 | 36.55 | 0.19 |
| 2025 | Car occupants | 65921 | 619 | 10190 | 55112 | 10809 | 16.40 | 36.90 |
| 2025 | Pedestrians | 19978 | 364 | 5831 | 13783 | 6195 | 31.01 | 21.15 |
| 2025 | Motorcyclists | 15447 | 386 | 5616 | 9445 | 6002 | 38.86 | 20.49 |
| 2025 | Cyclists | 16042 | 79 | 4224 | 11739 | 4303 | 26.82 | 14.69 |
| 2025 | Goods vehicle occupants | 4648 | 43 | 726 | 3879 | 769 | 16.54 | 2.62 |
| 2025 | Personal powered transporters | 1227 | 10 | 432 | 785 | 442 | 36.02 | 1.51 |
| 2025 | Bus, coach and minibus occupants | 2269 | 8 | 353 | 1908 | 361 | 15.91 | 1.23 |
| 2025 | Taxi / private hire occupants | 1599 | 7 | 167 | 1425 | 174 | 10.88 | 0.59 |
| 2025 | Other or unknown | 322 | 7 | 109 | 206 | 116 | 36.02 | 0.40 |
| 2025 | Mobility scooter riders | 271 | 10 | 69 | 192 | 79 | 29.15 | 0.27 |
| 2025 | Other specified road users | 159 | 5 | 41 | 113 | 46 | 28.93 | 0.16 |

### A.3 Temporal and road context controls

| Field | Code / interval | Collisions |
| --- | --- | ---: |
| Day of week | 1 | 34284 |
| Day of week | 2 | 42648 |
| Day of week | 3 | 45208 |
| Day of week | 4 | 46033 |
| Day of week | 5 | 46556 |
| Day of week | 6 | 50373 |
| Day of week | 7 | 41608 |
| Road type | 1 | 18946 |
| Road type | 2 | 6858 |
| Road type | 3 | 44693 |
| Road type | 6 | 223453 |
| Road type | 7 | 5062 |
| Road type | 9 | 7698 |
| Speed limit | -1 | 3 |
| Speed limit | 20 | 56868 |
| Speed limit | 30 | 154107 |
| Speed limit | 40 | 26989 |
| Speed limit | 50 | 13883 |
| Speed limit | 60 | 38147 |
| Speed limit | 70 | 16713 |
| Light conditions | -1 | 22 |
| Light conditions | 1 | 218605 |
| Light conditions | 4 | 63949 |
| Light conditions | 5 | 2227 |
| Light conditions | 6 | 17005 |
| Light conditions | 7 | 4902 |
| Hour | 0 | 4877 |
| Hour | 1 | 3317 |
| Hour | 2 | 2437 |
| Hour | 3 | 1997 |
| Hour | 4 | 1856 |
| Hour | 5 | 2925 |
| Hour | 6 | 5723 |
| Hour | 7 | 12515 |
| Hour | 8 | 19917 |
| Hour | 9 | 13543 |
| Hour | 10 | 13459 |
| Hour | 11 | 15395 |
| Hour | 12 | 17353 |
| Hour | 13 | 18215 |
| Hour | 14 | 19462 |
| Hour | 15 | 25298 |
| Hour | 16 | 25844 |
| Hour | 17 | 26877 |
| Hour | 18 | 21538 |
| Hour | 19 | 16385 |
| Hour | 20 | 12042 |
| Hour | 21 | 10259 |
| Hour | 22 | 8761 |
| Hour | 23 | 6715 |

Selected Phase E4 reference values (not additional risk metrics): June 27,539 / 90 calendar days = 305.99; November 27,268 / 90 = 302.98; September 26,436 / 90 = 293.73; February 22,250 / 85 = 261.76. Highest hour 17:00–17:59 (26,877), lowest 04:00–04:59 (1,856). 60 mph: 38,147 collisions, 16,106 KSI, 28.69% share. Single carriageway: 223,453 collisions, 66,064 KSI, 23.42%; daylight: 218,605 collisions, 57,268 KSI, 20.80%. Compare all remaining KSI distributions with original Phase E4 SQL during H2/H6.

### A.4 Geographic recurrence controls

| Years in top 20 | Districts | Collisions | Casualties | KSI | Top 20 2023 | Top 20 2024 | Top 20 2025 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 16 | 45858 | 58240 | 12938 | 16 | 16 | 16 |
| 2 | 4 | 6780 | 8765 | 2358 | 4 | 3 | 1 |
| 1 | 4 | 7041 | 8886 | 1897 | 0 | 1 | 3 |
| 0 | 329 | 247031 | 313241 | 67399 | 0 | 0 | 0 |
| Total | 353 | 306710 | 389132 | 84592 | 20 | 20 | 20 |

Birmingham E08000025: 6,802 collisions, 9,044 casualties, 1,505 KSI; annual collisions 2,199/2,296/2,307 and KSI 498/534/473. Recurring top-20 at least once: 24 distinct codes, 17,193 pooled KSI (20.32%). Three-year top-10 district ranking and annual rank details must match Phase E5 using identical tie-breakers.

## Appendix B — Fixed investigation controls

### B.1 Shortlist and quality controls

| ID | Road | mph | Light | Collisions | Casualties | KSI | Share % | Missing coords | Out of bounds | Heathrow | District codes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F-01 | 6 | 30 | 1 | 89644 | 107703 | 22070 | 20.49 | 3 | 0 | 16 | 352 |
| F-02 | 6 | 60 | 1 | 24780 | 36567 | 10671 | 29.18 | 1 | 0 | 0 | 303 |
| F-03 | 6 | 30 | 4 | 29335 | 36404 | 9090 | 24.97 | 3 | 0 | 10 | 351 |
| F-04 | 6 | 20 | 1 | 29571 | 33084 | 6570 | 19.86 | 1 | 0 | 5 | 341 |
| F-05 | 6 | 60 | 6 | 8370 | 12642 | 3934 | 31.12 | 0 | 0 | 0 | 293 |
| F-06 | 6 | 40 | 1 | 11228 | 15760 | 3665 | 23.26 | 2 | 0 | 0 | 347 |
| F-07 | 3 | 70 | 1 | 9698 | 14920 | 2732 | 18.31 | 1 | 0 | 0 | 300 |
| F-08 | 6 | 20 | 4 | 10696 | 12358 | 2696 | 21.82 | 0 | 0 | 1 | 300 |
| F-09 | 6 | 50 | 1 | 5924 | 8900 | 2357 | 26.48 | 0 | 0 | 0 | 299 |
| F-10 | 3 | 30 | 1 | 8290 | 10461 | 1834 | 17.53 | 0 | 0 | 2 | 314 |

All candidates have 3 eligible years; no shortlisted exceptional -1 road/speed/light code. Candidate quality controls are from prior Phase F evidence; verify against the complete finding cards and live MySQL during H2 (not a fresh quality audit). Distinct district counts are not additive. Totals: 227,536 collisions (74.19%), 288,799 casualties (74.22%), 65,619 KSI (77.57%); 11 incomplete coordinate records, 0 out-of-bounds nonmissing coordinates, 34 Heathrow-coded collisions. Coverage describes deliberately selected high-burden categories, not predictive accuracy.

### B.2 Annual evidence controls

| ID | Year | Casualties | KSI | Share % |
| --- | ---: | ---: | ---: | ---: |
| F-01 | 2023 | 37946 | 7441 | 19.61 |
| F-01 | 2024 | 35093 | 7097 | 20.22 |
| F-01 | 2025 | 34664 | 7532 | 21.73 |
| F-02 | 2023 | 12363 | 3555 | 28.76 |
| F-02 | 2024 | 12118 | 3490 | 28.80 |
| F-02 | 2025 | 12086 | 3626 | 30.00 |
| F-03 | 2023 | 13001 | 3100 | 23.84 |
| F-03 | 2024 | 12106 | 3029 | 25.02 |
| F-03 | 2025 | 11297 | 2961 | 26.21 |
| F-04 | 2023 | 10087 | 1816 | 18.00 |
| F-04 | 2024 | 11054 | 2206 | 19.96 |
| F-04 | 2025 | 11943 | 2548 | 21.33 |
| F-05 | 2023 | 4210 | 1272 | 30.21 |
| F-05 | 2024 | 4182 | 1242 | 29.70 |
| F-05 | 2025 | 4250 | 1420 | 33.41 |
| F-06 | 2023 | 5360 | 1212 | 22.61 |
| F-06 | 2024 | 5202 | 1191 | 22.90 |
| F-06 | 2025 | 5198 | 1262 | 24.28 |
| F-07 | 2023 | 5102 | 877 | 17.19 |
| F-07 | 2024 | 4824 | 910 | 18.86 |
| F-07 | 2025 | 4994 | 945 | 18.92 |
| F-08 | 2023 | 3835 | 766 | 19.97 |
| F-08 | 2024 | 4166 | 952 | 22.85 |
| F-08 | 2025 | 4357 | 978 | 22.45 |
| F-09 | 2023 | 2939 | 757 | 25.76 |
| F-09 | 2024 | 2998 | 788 | 26.28 |
| F-09 | 2025 | 2963 | 812 | 27.40 |
| F-10 | 2023 | 3703 | 644 | 17.39 |
| F-10 | 2024 | 3420 | 564 | 16.49 |
| F-10 | 2025 | 3338 | 626 | 18.75 |

Phase F historical comparison: subtract displayed percentages (not full-precision ratios) for the following controls.

| ID | 2025 minus 2023 KSI | Share change (pp) |
| --- | ---: | ---: |
| F-01 | +91 | +2.12 |
| F-02 | +71 | +1.24 |
| F-03 | -139 | +2.37 |
| F-04 | +732 | +3.33 |
| F-05 | +148 | +3.20 |
| F-06 | +50 | +1.67 |
| F-07 | +68 | +1.73 |
| F-08 | +212 | +2.48 |
| F-09 | +55 | +1.64 |
| F-10 | -18 | +1.36 |

## 11. Open implementation checks

- Verify local repository placement and actual Git status; no repository change is claimed by this draft.
- Confirm source manifest/release comparability, official supplemental district reference details and full candidate quality/narrative evidence at H2.
- Validate lookup coverage and row preservation on implemented views; the expected 100% is not yet achieved in a live reporting layer.
- Reconcile revised grouping in Power BI; no new independent Excel audit has yet been performed.
- Verify exact SQL/PBI types, DAX contexts, view performance, visual layouts and file-sharing strategy during their implementation checkpoints.

**H1 exit condition:** Blueprint reviewed, saved and committed, and any unresolved decisions explicitly documented. No SQL view, DAX measure, report visual or Power BI file is represented as implemented by this document.
