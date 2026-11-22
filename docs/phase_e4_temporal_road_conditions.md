# Phase E4 — Temporal and Road-Condition Analysis

## 1. Objective

Analyse recorded road collision and casualty patterns across Great Britain during 2023–2025.

The analysis investigates:

- Calendar month and average daily collision counts.
- Day of week.
- Hour of day.
- Road type.
- Posted speed limit.
- Lighting conditions.

The purpose is to identify recurring patterns and potential road-safety investigation priorities, not to establish causation.

## 2. Data Sources

**Source:** Department for Transport STATS19, 2023–2025.

**Database:** `road_analysis`

**Tables:**
- `collisions` — one record per collision.
- `casualties` — one record per casualty.

**SQL file:** `sql/phase_e_temporal_road_conditions.sql`

### Dataset totals

| Metric | Value |
|---|---:|
| Recorded collisions | 306,710 |
| Recorded casualties | 389,132 |
| Killed or seriously injured (KSI) casualties | 84,592 |

KSI is defined as casualty severity codes 1 (fatal) and 2 (serious).

## 3. Methodology

### 3.1 Data grain and joins

The casualty table was aggregated by `collision_index` before joining it to the collision table.

This produced one casualty-summary row per collision, preventing duplicate inflation of collision counts.

The analysis calculated:

- Total collisions.
- Total casualties.
- KSI casualties.
- KSI share of recorded casualties.

### 3.2 KSI share

KSI share is calculated as:

**KSI share (%) = KSI casualties / Total casualties × 100**

The denominator is the number of recorded casualties within the relevant category.

It is not a collision rate or a population- or exposure-adjusted road-risk measure.

### 3.3 Monthly normalisation

Monthly collision totals were divided by the number of calendar days in each month across 2023–2025.

This accounts for differences in month length, including the leap day in February 2024.

It does not account for traffic volume or distance travelled.

## 4. Key Findings

### 4.1 Monthly collision patterns

June had the highest combined collision count across the study period, with 27,539 recorded collisions.

February had the lowest, with 22,250.

After adjusting for calendar days:

| Month | Collisions | Calendar days | Collisions per day |
|---|---:|---:|---:|
| June | 27,539 | 90 | 305.99 |
| November | 27,268 | 90 | 302.98 |
| September | 26,436 | 90 | 293.73 |
| February | 22,250 | 85 | 261.76 |

June remained the month with the highest average daily recorded collision count.

This indicates a descriptive seasonal pattern, not an exposure-adjusted increase in collision risk.

### 4.2 Day-of-week patterns

Friday had the highest recorded collision count.

| Day | Collisions | Casualties | KSI casualties | KSI share |
|---|---:|---:|---:|---:|
| Friday | 50,373 | 63,577 | 13,630 | 21.44% |
| Saturday | 41,608 | 55,286 | 12,738 | 23.04% |
| Sunday | 34,284 | 46,073 | 10,931 | 23.73% |

Weekend KSI shares were higher than Friday's, despite lower collision counts.

The day-of-week values were interpreted using the official STATS19 code list.

### 4.3 Hourly patterns

The highest recorded collision count occurred during 17:00–17:59.

| Hour | Collisions | KSI casualties | KSI share |
|---|---:|---:|---:|
| 17:00–17:59 | 26,877 | 6,949 | 20.52% |
| 16:00–16:59 | 25,844 | 6,755 | 20.62% |
| 15:00–15:59 | 25,298 | 6,743 | 20.98% |
| 02:00–02:59 | 2,437 | 947 | 28.55% |

The 02:00–02:59 period had the highest observed within-hour KSI share.

A high KSI share does not establish a higher likelihood of a collision occurring at that hour.

### 4.4 Road-type patterns

Single carriageways accounted for the largest number of recorded collisions.

| Road type | Collisions | KSI casualties | KSI share |
|---|---:|---:|---:|
| Single carriageway | 223,453 | 66,064 | 23.42% |
| Dual carriageway | 44,693 | 11,870 | 19.25% |
| Roundabout | 18,946 | 3,571 | 15.73% |

Road-type categories were interpreted using the official STATS19 data guide.

These figures do not account for differences in road length, traffic volume or vehicle kilometres travelled.

### 4.5 Speed-limit patterns

Roads with a recorded 30 mph speed limit accounted for the largest number of collisions.

| Speed limit | Collisions | KSI casualties | KSI share |
|---|---:|---:|---:|
| 20 mph | 56,868 | 12,205 | 19.12% |
| 30 mph | 154,107 | 38,545 | 20.66% |
| 60 mph | 38,147 | 16,106 | 28.69% |
| 70 mph | 16,713 | 4,947 | 19.46% |

Three collisions have speed-limit code `-1`, meaning missing or out-of-range data.

The analysis does not assume that posted speed limits equal actual vehicle speeds or that speed limits alone explain severity differences.

### 4.6 Lighting conditions

Daylight accounted for the largest number of recorded collisions.

| Lighting condition | Collisions | KSI casualties | KSI share |
|---|---:|---:|---:|
| Daylight | 218,605 | 57,268 | 20.80% |
| Darkness — lights lit | 63,949 | 18,037 | 22.56% |
| Darkness — no lighting | 17,005 | 7,395 | 29.36% |

Darkness without lighting had a higher observed KSI share than daylight.

This difference is descriptive and may reflect multiple interacting factors, including road type, location, traffic composition and travel speeds.

## 5. Validation

Eight SQL queries were executed.

The reconciliation query confirmed:

| Check | Result |
|---|---|
| Collision count | 306,710 |
| Casualty count | 389,132 |
| KSI casualty count | 84,592 |
| SQL NULL dates | 0 |
| SQL NULL weekdays | 0 |
| SQL NULL times | 0 |
| SQL NULL road types | 0 |
| SQL NULL speed limits | 0 |
| SQL NULL lighting conditions | 0 |
| Reconciliation | PASS |

The absence of SQL NULL values does not guarantee that all coded values are valid.

Category descriptions were verified against the official STATS19 code list.

The monthly calendar-day calculation was independently checked in MySQL.

## 6. Limitations

1. The analysis uses recorded police-reported collisions and casualties rather than every road incident.
2. Counts are not adjusted for traffic volume, road length or vehicle kilometres travelled.
3. KSI shares describe severity among recorded casualties, not collision probability.
4. Three years of pooled data provide a descriptive overview but are insufficient to establish a stable long-term seasonal trend.
5. Different reporting practices and severity classifications may affect comparisons.
6. Monthly calendar-day normalisation does not account for holidays, weekdays or traffic exposure.
7. The analysis does not establish causal relationships between environmental conditions and collision severity.

## 7. Potential Investigation Priorities

The findings suggest areas for further investigation:

- Late-afternoon collision concentrations.
- Differences between daytime and unlit-darkness casualty severity composition.
- High KSI shares on roads with recorded 60 mph speed limits.
- Seasonal and weekend patterns.
- The concentration of recorded collisions on single carriageways.

These are investigation priorities, not proven causes or evidence that a particular intervention would reduce collisions.

## 8. Next Phase

**Phase E5 — Geography and Recurrence**

Investigate geographic concentrations of recorded collisions and KSI casualties, using validated location fields and explicit handling of missing coordinates and unusual local-authority codes.
