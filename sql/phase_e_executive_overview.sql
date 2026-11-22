
-- ============================================================
-- PHASE E2: EXECUTIVE OVERVIEW
-- QUERY 1: ANNUAL COLLISION AND CASUALTY TOTALS
-- ============================================================

-- Business question:
-- How many collisions and casualties were recorded each year?

-- Grain: One row per reporting year.
-- Metrics:
--   total_collisions = number of distinct collision records
--   total_casualties = number of casualty records
--
-- Note: Aggregate the two tables separately to avoid
-- inflating collision counts when joining to casualties.

WITH annual_collisions AS (
    SELECT
        collision_year,
        COUNT(DISTINCT collision_index) AS total_collisions
    FROM collisions
    GROUP BY collision_year
),

annual_casualties AS (
    SELECT
        collision_year,
        COUNT(*) AS total_casualties
    FROM casualties
    GROUP BY collision_year
)

SELECT
    co.collision_year,
    co.total_collisions,
    ca.total_casualties

FROM annual_collisions co

INNER JOIN annual_casualties ca
    ON co.collision_year = ca.collision_year

ORDER BY co.collision_year;



-- ============================================================
-- QUERY 2: YEAR-OVER-YEAR CHANGES
-- ============================================================

-- Business question:
-- How did recorded collision and casualty totals change
-- compared with the previous year?
--
-- Grain: One row per reporting year.
-- Denominator: Previous year's total for each measure.
-- A negative percentage means a decrease.
-- A positive percentage means an increase.

WITH annual_collisions AS (
    SELECT
        collision_year,
        COUNT(DISTINCT collision_index) AS total_collisions
    FROM collisions
    GROUP BY collision_year
),

annual_casualties AS (
    SELECT
        collision_year,
        COUNT(*) AS total_casualties
    FROM casualties
    GROUP BY collision_year
),

annual_totals AS (
    SELECT
        co.collision_year,
        co.total_collisions,
        ca.total_casualties
    FROM annual_collisions co
    INNER JOIN annual_casualties ca
        ON co.collision_year = ca.collision_year
),

year_comparison AS (
    SELECT
        collision_year,
        total_collisions,
        total_casualties,

        LAG(total_collisions) OVER (
            ORDER BY collision_year
        ) AS previous_year_collisions,

        LAG(total_casualties) OVER (
            ORDER BY collision_year
        ) AS previous_year_casualties

    FROM annual_totals
)

SELECT
    collision_year,
    total_collisions,
    total_casualties,
    previous_year_collisions,
    previous_year_casualties,

    ROUND(
        100.0 * (total_collisions - previous_year_collisions)
        / NULLIF(previous_year_collisions, 0),
        2
    ) AS collision_yoy_pct,

    ROUND(
        100.0 * (total_casualties - previous_year_casualties)
        / NULLIF(previous_year_casualties, 0),
        2
    ) AS casualty_yoy_pct

FROM year_comparison
ORDER BY collision_year;


-- ============================================================
-- QUERY 3: ANNUAL COLLISION SEVERITY DISTRIBUTION
-- ============================================================

-- Business question:
-- How are recorded collisions distributed across
-- fatal, serious, and slight severity categories?
--
-- Grain: One row per year and collision severity.
-- Numerator: Collisions in the given severity category.
-- Denominator: All collisions recorded in that year.
--
-- Severity codes:
-- 1 = Fatal
-- 2 = Serious
-- 3 = Slight
--
-- Important:
-- Collision severity describes the overall collision,
-- not the number of casualties with that severity.

WITH severity_counts AS (
    SELECT
        collision_year,
        collision_severity,
        COUNT(DISTINCT collision_index) AS collision_count
    FROM collisions
    GROUP BY
        collision_year,
        collision_severity
)

SELECT
    collision_year,

    collision_severity,

    CASE collision_severity
        WHEN 1 THEN 'Fatal'
        WHEN 2 THEN 'Serious'
        WHEN 3 THEN 'Slight'
    END AS severity_label,

    collision_count,

    SUM(collision_count) OVER (
        PARTITION BY collision_year
    ) AS annual_total_collisions,

    ROUND(
        100.0 * collision_count
        / NULLIF(
            SUM(collision_count) OVER (
                PARTITION BY collision_year
            ),
            0
        ),
        2
    ) AS severity_share_pct

FROM severity_counts

ORDER BY
    collision_year,
    collision_severity;


-- ============================================================
-- QUERY 4: ANNUAL CASUALTY SEVERITY DISTRIBUTION
-- ============================================================

-- Question: How many casualties were recorded at each
-- severity level, and what share did they represent?
-- Grain: One row per year and casualty severity.
-- Denominator: All casualties in the same year.
-- Codes: 1=Fatal, 2=Serious, 3=Slight.

WITH severity_counts AS (
    SELECT
        collision_year,
        casualty_severity,
        COUNT(*) AS casualty_count
    FROM casualties
    GROUP BY collision_year, casualty_severity
)
SELECT
    collision_year,
    casualty_severity,
    CASE casualty_severity
        WHEN 1 THEN 'Fatal'
        WHEN 2 THEN 'Serious'
        WHEN 3 THEN 'Slight'
    END AS severity_label,
    casualty_count,
    SUM(casualty_count) OVER (
        PARTITION BY collision_year
    ) AS annual_total_casualties,
    ROUND(
        100.0 * casualty_count
        / NULLIF(
            SUM(casualty_count) OVER (
                PARTITION BY collision_year
            ), 0
        ),
        2
    ) AS severity_share_pct
FROM severity_counts
ORDER BY collision_year, casualty_severity;


-- ============================================================
-- QUERY 5: ANNUAL KSI CASUALTIES AND YOY CHANGE
-- ============================================================

-- Question: How did the number of fatal or seriously
-- injured casualties change each year?
-- Grain: One row per year.
-- Numerator: Casualties with severity 1 or 2.
-- YoY denominator: Previous year's KSI count.
-- KSI is a casualty-level metric, not a collision count.

WITH annual_ksi AS (
    SELECT
        collision_year,
        SUM(CASE
            WHEN casualty_severity = 1 THEN 1 ELSE 0
        END) AS fatal_casualties,
        SUM(CASE
            WHEN casualty_severity = 2 THEN 1 ELSE 0
        END) AS serious_casualties,
        SUM(CASE
            WHEN casualty_severity IN (1,2) THEN 1 ELSE 0
        END) AS ksi_casualties
    FROM casualties
    GROUP BY collision_year
),
year_comparison AS (
    SELECT
        collision_year,
        fatal_casualties,
        serious_casualties,
        ksi_casualties,
        LAG(ksi_casualties) OVER (
            ORDER BY collision_year
        ) AS previous_year_ksi
    FROM annual_ksi
)
SELECT
    collision_year,
    fatal_casualties,
    serious_casualties,
    ksi_casualties,
    previous_year_ksi,
    ROUND(
        100.0 * (ksi_casualties - previous_year_ksi)
        / NULLIF(previous_year_ksi, 0),
        2
    ) AS ksi_yoy_pct
FROM year_comparison
ORDER BY collision_year;


-- ============================================================
-- QUERY 6: ANNUAL CASUALTY SEVERITY SHARES
-- ============================================================

-- Question: What proportion of recorded casualties
-- were fatal, serious, or KSI?
-- Grain: One row per year.
-- Denominator: All recorded casualties in that year.
-- This is a composition measure, not a road-risk rate.

SELECT
    collision_year,
    COUNT(*) AS total_casualties,

    SUM(CASE
        WHEN casualty_severity = 1 THEN 1 ELSE 0
    END) AS fatal_casualties,

    SUM(CASE
        WHEN casualty_severity = 2 THEN 1 ELSE 0
    END) AS serious_casualties,

    SUM(CASE
        WHEN casualty_severity IN (1,2) THEN 1 ELSE 0
    END) AS ksi_casualties,

    ROUND(
        100.0 * SUM(CASE
            WHEN casualty_severity = 1 THEN 1 ELSE 0
        END) / NULLIF(COUNT(*), 0),
        2
    ) AS fatal_share_pct,

    ROUND(
        100.0 * SUM(CASE
            WHEN casualty_severity = 2 THEN 1 ELSE 0
        END) / NULLIF(COUNT(*), 0),
        2
    ) AS serious_share_pct,

    ROUND(
        100.0 * SUM(CASE
            WHEN casualty_severity IN (1,2) THEN 1 ELSE 0
        END) / NULLIF(COUNT(*), 0),
        2
    ) AS ksi_share_pct

FROM casualties
GROUP BY collision_year
ORDER BY collision_year;


-- ============================================================
-- QUERY 7: ANNUAL SEVERITY RECONCILIATION
-- ============================================================

-- Question: Do annual severity-category totals equal
-- the overall annual collision and casualty totals?
-- Grain: One row per year.
-- Denominator: Annual records in each source table.

WITH collision_summary AS (
    SELECT
        collision_year,
        COUNT(DISTINCT collision_index) AS total_collisions,
        COUNT(DISTINCT CASE
            WHEN collision_severity IN (1,2,3)
            THEN collision_index
        END) AS classified_collisions
    FROM collisions
    GROUP BY collision_year
),
casualty_summary AS (
    SELECT
        collision_year,
        COUNT(*) AS total_casualties,
        SUM(CASE
            WHEN casualty_severity IN (1,2,3)
            THEN 1 ELSE 0
        END) AS classified_casualties
    FROM casualties
    GROUP BY collision_year
)
SELECT
    co.collision_year,
    co.total_collisions,
    co.classified_collisions,
    ca.total_casualties,
    ca.classified_casualties,
    CASE
        WHEN co.total_collisions = co.classified_collisions
         AND ca.total_casualties = ca.classified_casualties
        THEN 'PASS'
        ELSE 'FAIL'
    END AS reconciliation_status
FROM collision_summary co
INNER JOIN casualty_summary ca
    ON co.collision_year = ca.collision_year
ORDER BY co.collision_year;
