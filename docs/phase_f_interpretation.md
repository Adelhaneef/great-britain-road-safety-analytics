# Phase F3 — Annual Severity Interpretation

## 1. Purpose

This report interprets annual casualty and KSI patterns for the 10 investigation candidates selected in Phase F2.

**Study period:** 2023–2025

**Data source:** Official STATS19 collision and casualty records.

**Database:** `road_analysis` (MySQL).

**Supporting files:**
- `docs/phase_f_screening_methodology.md`
- `docs/phase_f_shortlist_validation.md`
- `sql/phase_f_investigation_shortlist.sql`
- `sql/phase_f_annual_severity.sql`

The goal is to identify recorded patterns that warrant further investigation, not to establish causal relationships or exposure-adjusted road-user risk.

## 2. Metric definitions

### Recorded KSI casualties

Number of casualty records classified as fatal or serious.

KSI is defined using casualty severity codes 1 and 2.

### KSI share

KSI share (%) = (Recorded KSI casualties / Total recorded casualties) × 100.

This describes the severity distribution among recorded casualties.

It does not measure the probability of a collision, the probability of injury, or road-user risk.

### Absolute KSI change

Recorded KSI casualties in 2025 minus recorded KSI casualties in 2023.

A positive value indicates a higher recorded count in 2025.

A negative value indicates a lower recorded count.

### KSI share change

KSI share in 2025 minus KSI share in 2023.

The difference is expressed in percentage points (pp), not percentage growth.

## 3. Annual comparison

| Candidate | KSI 2023 | KSI 2024 | KSI 2025 | KSI change 2023–2025 | Share 2023 | Share 2025 | Share change (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|
| F-01 | 7441 | 7097 | 7532 | +91 | 19.61% | 21.73% | +2.12 |
| F-02 | 3555 | 3490 | 3626 | +71 | 28.76% | 30.00% | +1.24 |
| F-03 | 3100 | 3029 | 2961 | -139 | 23.84% | 26.21% | +2.37 |
| F-04 | 1816 | 2206 | 2548 | +732 | 18.00% | 21.33% | +3.33 |
| F-05 | 1272 | 1242 | 1420 | +148 | 30.21% | 33.41% | +3.20 |
| F-06 | 1212 | 1191 | 1262 | +50 | 22.61% | 24.28% | +1.67 |
| F-07 | 877 | 910 | 945 | +68 | 17.19% | 18.92% | +1.73 |
| F-08 | 766 | 952 | 978 | +212 | 19.97% | 22.45% | +2.48 |
| F-09 | 757 | 788 | 812 | +55 | 25.76% | 27.40% | +1.64 |
| F-10 | 644 | 564 | 626 | -18 | 17.39% | 18.75% | +1.36 |

Note: Share changes are calculated from the displayed two-decimal percentages. Any apparent change should be interpreted descriptively.


## 4. Key observations

### 4.1 F-01 — Highest recorded KSI burden

**Conditions:** Single carriageway, 30 mph, daylight.

F-01 recorded 22,070 KSI casualties across 2023–2025, the highest recorded burden among the shortlisted candidates.

Annual KSI counts were 7,441, 7,097, and 7,532.

KSI share increased from 19.61% in 2023 to 21.73% in 2025.

This combination warrants investigation because of its large recorded casualty burden.

However, the high count may reflect the prevalence of these road conditions and the volume of road travel associated with them.

### 4.2 F-03 — Lower KSI counts but higher KSI share

**Conditions:** Single carriageway, 30 mph, darkness with lights lit.

Recorded KSI casualties declined from 3,100 in 2023 to 2,961 in 2025.

Over the same period, recorded total casualties fell from 13,001 to 11,297.

KSI share increased from 23.84% to 26.21%.

This demonstrates why casualty burden and severity share must be interpreted separately.

The higher severity share does not establish an increased probability of injury.

### 4.3 F-04 — Increasing recorded casualty burden

**Conditions:** Single carriageway, 20 mph, daylight.

Recorded KSI casualties increased from 1,816 in 2023 to 2,548 in 2025.

Total casualties increased from 10,087 to 11,943.

KSI share increased from 18.00% to 21.33%.

This combination warrants further investigation because both recorded casualty volume and the KSI proportion were higher in 2025.

Possible explanations include changes in travel activity, geographic coverage, road classification, reporting practices, and the mix of road users involved.

The data does not demonstrate that 20 mph limits increased casualty severity or that changing a speed limit caused the observed pattern.

### 4.4 F-05 — Highest 2025 KSI share among shortlisted candidates

**Conditions:** Single carriageway, 60 mph, darkness without lighting.

The recorded KSI share was 30.21% in 2023 and 33.41% in 2025.

Recorded KSI casualties increased from 1,272 to 1,420.

F-05 had the highest 2025 KSI share among the 10 shortlisted candidates.

This warrants review of the characteristics associated with the recorded casualties, but it does not establish that darkness without lighting caused the severe outcomes.

Potential alternative explanations include different traffic volumes, road-user composition, road environments, speed distributions, and journey patterns.

## 5. Other candidate observations

### F-02 — Single carriageway, 60 mph, daylight

Recorded KSI casualties increased from 3,555 to 3,626, while KSI share increased from 28.76% to 30.00%.

### F-06 — Single carriageway, 40 mph, daylight

Recorded KSI casualties increased from 1,212 to 1,262, while KSI share increased from 22.61% to 24.28%.

### F-07 — Dual carriageway, 70 mph, daylight

Recorded KSI casualties increased from 877 to 945, while KSI share increased from 17.19% to 18.92%.

### F-08 — Single carriageway, 20 mph, darkness with lights lit

Recorded KSI casualties increased from 766 to 978, while KSI share increased from 19.97% to 22.45%.

### F-09 — Single carriageway, 50 mph, daylight

Recorded KSI casualties increased from 757 to 812, while KSI share increased from 25.76% to 27.40%.

### F-10 — Dual carriageway, 30 mph, daylight

Recorded KSI casualties decreased from 644 to 626, while KSI share increased from 17.39% to 18.75%.

## 6. Cross-candidate observations

### 6.1 Burden and severity share are different

F-01 has the greatest recorded KSI burden, but F-05 has the highest KSI share in 2025.

Neither metric independently measures exposure-adjusted road-user risk.

### 6.2 KSI share increased in every shortlisted candidate

All 10 candidates recorded a higher KSI share in 2025 than in 2023.

This is a descriptive observation within a selected group of category combinations.

It does not establish a general trend across all Great Britain road collisions or casualties, and it does not establish a common cause.

### 6.3 Absolute counts do not necessarily move in the same direction as severity share

F-03 and F-10 both recorded lower KSI casualty counts in 2025 than in 2023, while their KSI shares increased.

- F-03: KSI casualties decreased from 3,100 to 2,961, while KSI share increased from 23.84% to 26.21%.
- F-10: KSI casualties decreased from 644 to 626, while KSI share increased from 17.39% to 18.75%.

These observations demonstrate that absolute casualty burden and severity composition can move in different directions.

Both measures should therefore be considered together when interpreting recorded road-safety patterns.

The findings do not establish changes in exposure-adjusted road-user risk or causal relationships.

## 7. Conclusion

The annual interpretation of the ten shortlisted configurations identifies several distinct reasons for further road-safety investigation, including substantial recorded KSI burden, elevated severity shares, and changes in recorded casualty composition across years.

All findings remain descriptive and must be interpreted alongside the documented screening methodology, data-quality limitations, reporting considerations, and absence of exposure denominators.

The results support evidence-based follow-up investigations and will inform the Investigation Priorities page of the Power BI report.