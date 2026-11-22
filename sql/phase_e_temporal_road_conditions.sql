
-- ============================================================
-- PHASE E4: TEMPORAL AND ROAD-CONDITION PATTERNS
-- Source: STATS19, 2023-2025
-- Database: road_analysis
-- ============================================================

USE road_analysis;


-- ============================================================
-- QUERY 1: MONTHLY PATTERNS
-- ============================================================

-- Question: Which calendar months have the highest
-- recorded collision and KSI casualty counts?
-- Grain: One row per calendar month, pooled across years.
-- KSI share denominator: All casualties in that month.
-- Pooling years shows recurring seasonal patterns,
-- not the trend within a particular year.

WITH casualty_summary AS (
    SELECT
        collision_index,
        COUNT(*) AS casualty_count,
        SUM(CASE WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END) AS ksi_count
    FROM casualties
    GROUP BY collision_index
)
SELECT
    MONTH(co.date) AS month_number,
    MONTHNAME(co.date) AS month_name,
    COUNT(DISTINCT co.collision_index) AS total_collisions,
    SUM(ca.casualty_count) AS total_casualties,
    SUM(ca.ksi_count) AS ksi_casualties,
    ROUND(
        100.0 * SUM(ca.ksi_count)
        / NULLIF(SUM(ca.casualty_count), 0),
        2
    ) AS ksi_share_pct
FROM collisions co
INNER JOIN casualty_summary ca
    ON co.collision_index = ca.collision_index
GROUP BY MONTH(co.date), MONTHNAME(co.date)
ORDER BY month_number;


-- ============================================================
-- QUERY 2: DAY-OF-WEEK PATTERNS
-- ============================================================

-- Question: How do collision and KSI counts vary
-- by recorded day of week?
-- Grain: One row per STATS19 day_of_week code.
-- Use the official code list before assigning labels.
-- KSI share denominator: All casualties for that day.

WITH casualty_summary AS (
    SELECT
        collision_index,
        COUNT(*) AS casualty_count,
        SUM(CASE WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END) AS ksi_count
    FROM casualties
    GROUP BY collision_index
)
SELECT
    co.day_of_week,
    COUNT(DISTINCT co.collision_index) AS total_collisions,
    SUM(ca.casualty_count) AS total_casualties,
    SUM(ca.ksi_count) AS ksi_casualties,
    ROUND(
        100.0 * SUM(ca.ksi_count)
        / NULLIF(SUM(ca.casualty_count), 0),
        2
    ) AS ksi_share_pct
FROM collisions co
INNER JOIN casualty_summary ca
    ON co.collision_index = ca.collision_index
GROUP BY co.day_of_week
ORDER BY co.day_of_week;


-- ============================================================
-- QUERY 3: HOURLY PATTERNS
-- ============================================================

-- Question: At what hours are recorded collisions
-- and KSI casualties most frequent?
-- Grain: One row per hour (0-23), plus a NULL group
-- if time is missing or cannot be interpreted.
-- KSI share denominator: All casualties in that hour.
-- HOUR() expects MySQL-compatible time values.

WITH casualty_summary AS (
    SELECT
        collision_index,
        COUNT(*) AS casualty_count,
        SUM(CASE WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END) AS ksi_count
    FROM casualties
    GROUP BY collision_index
)
SELECT
    HOUR(co.time) AS collision_hour,
    COUNT(DISTINCT co.collision_index) AS total_collisions,
    SUM(ca.casualty_count) AS total_casualties,
    SUM(ca.ksi_count) AS ksi_casualties,
    ROUND(
        100.0 * SUM(ca.ksi_count)
        / NULLIF(SUM(ca.casualty_count), 0),
        2
    ) AS ksi_share_pct
FROM collisions co
INNER JOIN casualty_summary ca
    ON co.collision_index = ca.collision_index
GROUP BY HOUR(co.time)
ORDER BY collision_hour;


-- ============================================================
-- QUERY 4: ROAD TYPE
-- ============================================================

-- Question: How are recorded collisions and casualties
-- distributed across road-type codes?
-- Grain: One row per road_type code.
-- KSI share denominator: Casualties on that road type.
-- Counts do not account for road length or traffic volume.

WITH casualty_summary AS (
    SELECT
        collision_index,
        COUNT(*) AS casualty_count,
        SUM(CASE WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END) AS ksi_count
    FROM casualties
    GROUP BY collision_index
)
SELECT
    co.road_type,
    COUNT(DISTINCT co.collision_index) AS total_collisions,
    SUM(ca.casualty_count) AS total_casualties,
    SUM(ca.ksi_count) AS ksi_casualties,
    ROUND(
        100.0 * SUM(ca.ksi_count)
        / NULLIF(SUM(ca.casualty_count), 0),
        2
    ) AS ksi_share_pct
FROM collisions co
INNER JOIN casualty_summary ca
    ON co.collision_index = ca.collision_index
GROUP BY co.road_type
ORDER BY total_collisions DESC;


-- ============================================================
-- QUERY 5: SPEED LIMIT
-- ============================================================

-- Question: How do recorded collision and casualty
-- patterns differ across posted speed-limit codes?
-- Grain: One row per speed_limit value.
-- KSI share denominator: Casualties in that speed category.
-- This does not measure risk or actual travelling speed.

WITH casualty_summary AS (
    SELECT
        collision_index,
        COUNT(*) AS casualty_count,
        SUM(CASE WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END) AS ksi_count
    FROM casualties
    GROUP BY collision_index
)
SELECT
    co.speed_limit,
    COUNT(DISTINCT co.collision_index) AS total_collisions,
    SUM(ca.casualty_count) AS total_casualties,
    SUM(ca.ksi_count) AS ksi_casualties,
    ROUND(
        100.0 * SUM(ca.ksi_count)
        / NULLIF(SUM(ca.casualty_count), 0),
        2
    ) AS ksi_share_pct
FROM collisions co
INNER JOIN casualty_summary ca
    ON co.collision_index = ca.collision_index
GROUP BY co.speed_limit
ORDER BY co.speed_limit;


-- ============================================================
-- QUERY 6: LIGHT CONDITIONS
-- ============================================================

-- Question: How do collision and KSI casualty counts
-- differ across recorded light-condition codes?
-- Grain: One row per light_conditions code.
-- KSI share denominator: Casualties in that category.
-- Counts do not adjust for travel exposure by time of day.

WITH casualty_summary AS (
    SELECT
        collision_index,
        COUNT(*) AS casualty_count,
        SUM(CASE WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END) AS ksi_count
    FROM casualties
    GROUP BY collision_index
)
SELECT
    co.light_conditions,
    COUNT(DISTINCT co.collision_index) AS total_collisions,
    SUM(ca.casualty_count) AS total_casualties,
    SUM(ca.ksi_count) AS ksi_casualties,
    ROUND(
        100.0 * SUM(ca.ksi_count)
        / NULLIF(SUM(ca.casualty_count), 0),
        2
    ) AS ksi_share_pct
FROM collisions co
INNER JOIN casualty_summary ca
    ON co.collision_index = ca.collision_index
GROUP BY co.light_conditions
ORDER BY total_collisions DESC;


-- ============================================================
-- QUERY 7: TEMPORAL AND ROAD-CONDITION RECONCILIATION
-- ============================================================

-- Question: Do the analysis dimensions preserve all
-- collision and casualty records?
-- Grain: One summary row across all collisions.
-- Expected:
-- 306710 collisions
-- 389132 casualties
-- 84592 KSI casualties
--
-- Missing dimension values are counted, not dropped.

WITH casualty_summary AS (
    SELECT
        collision_index,
        COUNT(*) AS casualty_count,
        SUM(CASE WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END) AS ksi_count
    FROM casualties
    GROUP BY collision_index
),
reconciled AS (
    SELECT
        co.collision_index,
        co.date,
        co.day_of_week,
        co.time,
        co.road_type,
        co.speed_limit,
        co.light_conditions,
        ca.casualty_count,
        ca.ksi_count
    FROM collisions co
    LEFT JOIN casualty_summary ca
        ON co.collision_index = ca.collision_index
)
SELECT
    COUNT(DISTINCT collision_index) AS total_collisions,
    SUM(COALESCE(casualty_count, 0)) AS total_casualties,
    SUM(COALESCE(ksi_count, 0)) AS total_ksi,

    SUM(CASE WHEN date IS NULL
        THEN 1 ELSE 0 END) AS missing_dates,

    SUM(CASE WHEN day_of_week IS NULL
        THEN 1 ELSE 0 END) AS missing_weekdays,

    SUM(CASE WHEN time IS NULL
        THEN 1 ELSE 0 END) AS missing_times,

    SUM(CASE WHEN road_type IS NULL
        THEN 1 ELSE 0 END) AS missing_road_types,

    SUM(CASE WHEN speed_limit IS NULL
        THEN 1 ELSE 0 END) AS missing_speed_limits,

    SUM(CASE WHEN light_conditions IS NULL
        THEN 1 ELSE 0 END) AS missing_light_conditions,

    CASE
        WHEN COUNT(DISTINCT collision_index) = 306710
         AND SUM(COALESCE(casualty_count, 0)) = 389132
         AND SUM(COALESCE(ksi_count, 0)) = 84592
        THEN 'PASS'
        ELSE 'FAIL'
    END AS reconciliation_status

FROM reconciled;


-- ============================================================
-- QUERY 8: MONTHLY COLLISIONS PER CALENDAR DAY
-- ============================================================

-- Includes the actual number of days in each month
-- across 2023, 2024 and 2025, including leap years.
-- No traffic-exposure adjustment is implied.

WITH monthly_counts AS (
    SELECT
        MONTH(date) AS month_number,
        MONTHNAME(date) AS month_name,
        COUNT(*) AS total_collisions
    FROM collisions
    GROUP BY MONTH(date), MONTHNAME(date)
),
calendar_days AS (
    SELECT
        m.month_number,
        SUM(
            DAY(
                LAST_DAY(
                    STR_TO_DATE(
                        CONCAT(y.yr, '-',
                               LPAD(m.month_number, 2, '0'),
                               '-01'),
                        '%Y-%m-%d'
                    )
                )
            )
        ) AS days_in_study_period
    FROM (
        SELECT 1 AS month_number UNION ALL
        SELECT 2 UNION ALL SELECT 3 UNION ALL
        SELECT 4 UNION ALL SELECT 5 UNION ALL
        SELECT 6 UNION ALL SELECT 7 UNION ALL
        SELECT 8 UNION ALL SELECT 9 UNION ALL
        SELECT 10 UNION ALL SELECT 11 UNION ALL
        SELECT 12
    ) m
    CROSS JOIN (
        SELECT 2023 AS yr
        UNION ALL SELECT 2024
        UNION ALL SELECT 2025
    ) y
    GROUP BY m.month_number
)
SELECT
    mc.month_number,
    mc.month_name,
    mc.total_collisions,
    cd.days_in_study_period,
    ROUND(
        mc.total_collisions /
        NULLIF(cd.days_in_study_period, 0),
        2
    ) AS collisions_per_calendar_day
FROM monthly_counts mc
JOIN calendar_days cd
    ON mc.month_number = cd.month_number
ORDER BY mc.month_number;
