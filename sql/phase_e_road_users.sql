
-- ============================================================
-- PHASE E3: SEVERITY AND ROAD USERS
-- STEP E3.1: CATEGORY PROFILING
-- ============================================================

USE road_analysis;


-- QUERY 1: CASUALTY TYPE DISTRIBUTION
--
-- Question: Which casualty_type codes occur in our data?
-- Grain: One row per casualty_type code.
-- Denominator: All 389,132 casualty records.
-- No labels are assigned at this stage.

SELECT
    casualty_type,
    COUNT(*) AS total_casualties,
    COUNT(DISTINCT collision_index) AS collisions_with_type,
    ROUND(
        100.0 * COUNT(*) /
        NULLIF((SELECT COUNT(*) FROM casualties), 0),
        2
    ) AS share_of_all_casualties_pct
FROM casualties
GROUP BY casualty_type
ORDER BY total_casualties DESC, casualty_type;


-- QUERY 2: CASUALTY SEVERITY BY TYPE
--
-- Question: How many fatal, serious and slight
-- casualties occur within each casualty_type?
-- Grain: One row per casualty_type.
-- KSI = fatal + serious casualties.
-- KSI share denominator: All casualties of that type.

SELECT
    casualty_type,
    COUNT(*) AS total_casualties,

    SUM(CASE
        WHEN casualty_severity = 1 THEN 1 ELSE 0
    END) AS fatal_casualties,

    SUM(CASE
        WHEN casualty_severity = 2 THEN 1 ELSE 0
    END) AS serious_casualties,

    SUM(CASE
        WHEN casualty_severity = 3 THEN 1 ELSE 0
    END) AS slight_casualties,

    SUM(CASE
        WHEN casualty_severity IN (1, 2) THEN 1 ELSE 0
    END) AS ksi_casualties,

    ROUND(
        100.0 * SUM(CASE
            WHEN casualty_severity IN (1, 2)
            THEN 1 ELSE 0
        END) / NULLIF(COUNT(*), 0),
        2
    ) AS ksi_share_pct

FROM casualties
GROUP BY casualty_type
ORDER BY ksi_casualties DESC, casualty_type;


-- QUERY 3: CASUALTY TYPE YEARLY DISTRIBUTION
--
-- Question: Are casualty-type codes used consistently
-- across 2023, 2024 and 2025?
-- Grain: One row per year and casualty_type.
-- Denominator: Casualties in that year and type.

SELECT
    collision_year,
    casualty_type,
    COUNT(*) AS total_casualties,

    SUM(CASE
        WHEN casualty_severity IN (1, 2)
        THEN 1 ELSE 0
    END) AS ksi_casualties

FROM casualties
GROUP BY collision_year, casualty_type
ORDER BY collision_year, casualty_type;


-- ============================================================
-- QUERY 4: ROAD-USER GROUP SEVERITY SUMMARY
-- ============================================================

-- Question: Which road-user groups have the highest
-- recorded KSI casualty counts?
-- Grain: One row per road-user group.
-- KSI share denominator: All casualties in that group.
-- Codes 23 and 33 remain under classification review.

WITH classified AS (
    SELECT
        collision_year,
        casualty_severity,
        casualty_type,
        CASE
            WHEN casualty_type = 0
                THEN 'Pedestrians'
            WHEN casualty_type = 1
                THEN 'Cyclists'
            WHEN casualty_type IN (2,3,4,5,97)
                THEN 'Motorcyclists'
            WHEN casualty_type = 9
                THEN 'Car occupants'
            WHEN casualty_type = 8
                THEN 'Taxi/private-hire occupants'
            WHEN casualty_type IN (10,11)
                THEN 'Bus, coach and minibus occupants'
            WHEN casualty_type IN (19,20,21,98)
                THEN 'Goods vehicle occupants'
            WHEN casualty_type = 22
                THEN 'Mobility scooter riders'
            WHEN casualty_type IN (16,17,18)
                THEN 'Other specified road users'
            WHEN casualty_type IN (-1,90,99)
                THEN 'Other or unknown'
            WHEN casualty_type IN (23,33)
                THEN 'Classification review'
            ELSE 'Unmapped code'
        END AS road_user_group
    FROM casualties
)
SELECT
    road_user_group,
    COUNT(*) AS total_casualties,
    SUM(CASE WHEN casualty_severity = 1
        THEN 1 ELSE 0 END) AS fatal_casualties,
    SUM(CASE WHEN casualty_severity = 2
        THEN 1 ELSE 0 END) AS serious_casualties,
    SUM(CASE WHEN casualty_severity IN (1,2)
        THEN 1 ELSE 0 END) AS ksi_casualties,
    ROUND(
        100.0 * SUM(CASE
            WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0),
        2
    ) AS ksi_share_pct
FROM classified
GROUP BY road_user_group
ORDER BY ksi_casualties DESC;


-- ============================================================
-- QUERY 5: SHARE OF ALL RECORDED KSI CASUALTIES
-- ============================================================

-- Question: How much does each group contribute to
-- the total recorded KSI casualty count?
-- Grain: One row per road-user group.
-- Denominator: All KSI casualties across all groups.
-- This is different from the within-group KSI share.

WITH classified AS (
    SELECT
        casualty_severity,
        CASE
            WHEN casualty_type = 0 THEN 'Pedestrians'
            WHEN casualty_type = 1 THEN 'Cyclists'
            WHEN casualty_type IN (2,3,4,5,97)
                THEN 'Motorcyclists'
            WHEN casualty_type = 9 THEN 'Car occupants'
            WHEN casualty_type = 8
                THEN 'Taxi/private-hire occupants'
            WHEN casualty_type IN (10,11)
                THEN 'Bus, coach and minibus occupants'
            WHEN casualty_type IN (19,20,21,98)
                THEN 'Goods vehicle occupants'
            WHEN casualty_type = 22
                THEN 'Mobility scooter riders'
            WHEN casualty_type IN (16,17,18)
                THEN 'Other specified road users'
            WHEN casualty_type IN (-1,90,99)
                THEN 'Other or unknown'
            WHEN casualty_type IN (23,33)
                THEN 'Classification review'
            ELSE 'Unmapped code'
        END AS road_user_group
    FROM casualties
),
group_counts AS (
    SELECT
        road_user_group,
        SUM(CASE
            WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END) AS ksi_casualties
    FROM classified
    GROUP BY road_user_group
)
SELECT
    road_user_group,
    ksi_casualties,
    ROUND(
        100.0 * ksi_casualties
        / NULLIF(SUM(ksi_casualties) OVER (), 0),
        2
    ) AS share_of_all_ksi_pct
FROM group_counts
ORDER BY ksi_casualties DESC;


-- ============================================================
-- QUERY 6: ANNUAL ROAD-USER GROUP TRENDS
-- ============================================================

-- Question: How did each road-user group's recorded
-- casualty and KSI counts change across 2023-2025?
-- Grain: One row per year and road-user group.
-- Denominator for KSI share: Casualties in that
-- year and road-user group.

WITH classified AS (
    SELECT
        collision_year,
        casualty_severity,
        CASE
            WHEN casualty_type = 0 THEN 'Pedestrians'
            WHEN casualty_type = 1 THEN 'Cyclists'
            WHEN casualty_type IN (2,3,4,5,97)
                THEN 'Motorcyclists'
            WHEN casualty_type = 9 THEN 'Car occupants'
            WHEN casualty_type = 8
                THEN 'Taxi/private-hire occupants'
            WHEN casualty_type IN (10,11)
                THEN 'Bus, coach and minibus occupants'
            WHEN casualty_type IN (19,20,21,98)
                THEN 'Goods vehicle occupants'
            WHEN casualty_type = 22
                THEN 'Mobility scooter riders'
            WHEN casualty_type IN (16,17,18)
                THEN 'Other specified road users'
            WHEN casualty_type IN (-1,90,99)
                THEN 'Other or unknown'
            WHEN casualty_type IN (23,33)
                THEN 'Classification review'
            ELSE 'Unmapped code'
        END AS road_user_group
    FROM casualties
)
SELECT
    collision_year,
    road_user_group,
    COUNT(*) AS total_casualties,
    SUM(CASE WHEN casualty_severity IN (1,2)
        THEN 1 ELSE 0 END) AS ksi_casualties,
    ROUND(
        100.0 * SUM(CASE
            WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END)
        / NULLIF(COUNT(*), 0),
        2
    ) AS ksi_share_pct
FROM classified
GROUP BY collision_year, road_user_group
ORDER BY collision_year, ksi_casualties DESC;


-- ============================================================
-- QUERY 7: YEAR-OVER-YEAR KSI CHANGE BY ROAD-USER GROUP
-- ============================================================

-- Question: Which road-user groups experienced increases
-- or decreases in recorded KSI casualties?
-- Grain: One row per year and road-user group.
-- YoY denominator: Previous year's group KSI count.
-- Only compare consecutive reporting years.

WITH classified AS (
    SELECT
        collision_year,
        casualty_severity,
        CASE
            WHEN casualty_type = 0 THEN 'Pedestrians'
            WHEN casualty_type = 1 THEN 'Cyclists'
            WHEN casualty_type IN (2,3,4,5,97)
                THEN 'Motorcyclists'
            WHEN casualty_type = 9 THEN 'Car occupants'
            WHEN casualty_type = 8
                THEN 'Taxi/private-hire occupants'
            WHEN casualty_type IN (10,11)
                THEN 'Bus, coach and minibus occupants'
            WHEN casualty_type IN (19,20,21,98)
                THEN 'Goods vehicle occupants'
            WHEN casualty_type = 22
                THEN 'Mobility scooter riders'
            WHEN casualty_type IN (16,17,18)
                THEN 'Other specified road users'
            WHEN casualty_type IN (-1,90,99)
                THEN 'Other or unknown'
            WHEN casualty_type IN (23,33)
                THEN 'Classification review'
            ELSE 'Unmapped code'
        END AS road_user_group
    FROM casualties
),
annual_counts AS (
    SELECT
        collision_year,
        road_user_group,
        SUM(CASE
            WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END) AS ksi_casualties
    FROM classified
    GROUP BY collision_year, road_user_group
),
comparisons AS (
    SELECT
        collision_year,
        road_user_group,
        ksi_casualties,
        LAG(collision_year) OVER (
            PARTITION BY road_user_group
            ORDER BY collision_year
        ) AS previous_year,
        LAG(ksi_casualties) OVER (
            PARTITION BY road_user_group
            ORDER BY collision_year
        ) AS previous_year_ksi
    FROM annual_counts
)
SELECT
    collision_year,
    road_user_group,
    ksi_casualties,
    previous_year_ksi,
    CASE
        WHEN previous_year = collision_year - 1
        THEN ROUND(
            100.0 * (ksi_casualties - previous_year_ksi)
            / NULLIF(previous_year_ksi, 0),
            2
        )
        ELSE NULL
    END AS ksi_yoy_pct
FROM comparisons
ORDER BY collision_year, ksi_casualties DESC;


-- ============================================================
-- QUERY 8: ROAD-USER CLASSIFICATION RECONCILIATION
-- ============================================================

-- Question: Have all casualty records been accounted for
-- without silently losing or misclassifying any?
-- Grain: One summary row across all casualties.
-- Denominator: All 389132 casualty records.
-- Expected KSI casualties: 84592.
-- Expected classification review records: 4576.

WITH classified AS (
    SELECT
        casualty_severity,
        casualty_type,
        CASE
            WHEN casualty_type = 0 THEN 'Pedestrians'
            WHEN casualty_type = 1 THEN 'Cyclists'
            WHEN casualty_type IN (2,3,4,5,97)
                THEN 'Motorcyclists'
            WHEN casualty_type = 9 THEN 'Car occupants'
            WHEN casualty_type = 8
                THEN 'Taxi/private-hire occupants'
            WHEN casualty_type IN (10,11)
                THEN 'Bus, coach and minibus occupants'
            WHEN casualty_type IN (19,20,21,98)
                THEN 'Goods vehicle occupants'
            WHEN casualty_type = 22
                THEN 'Mobility scooter riders'
            WHEN casualty_type IN (16,17,18)
                THEN 'Other specified road users'
            WHEN casualty_type IN (-1,90,99)
                THEN 'Other or unknown'
            WHEN casualty_type IN (23,33)
                THEN 'Classification review'
            ELSE 'Unmapped code'
        END AS road_user_group
    FROM casualties
)
SELECT
    COUNT(*) AS total_casualties,
    SUM(CASE WHEN casualty_severity IN (1,2)
        THEN 1 ELSE 0 END) AS total_ksi,
    SUM(CASE WHEN road_user_group = 'Classification review'
        THEN 1 ELSE 0 END) AS classification_review_rows,
    SUM(CASE WHEN road_user_group = 'Unmapped code'
        THEN 1 ELSE 0 END) AS unmapped_rows,
    CASE
        WHEN COUNT(*) = 389132
         AND SUM(CASE WHEN casualty_severity IN (1,2)
             THEN 1 ELSE 0 END) = 84592
         AND SUM(CASE WHEN road_user_group = 'Classification review'
             THEN 1 ELSE 0 END) = 4576
         AND SUM(CASE WHEN road_user_group = 'Unmapped code'
             THEN 1 ELSE 0 END) = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS reconciliation_status
FROM classified;
