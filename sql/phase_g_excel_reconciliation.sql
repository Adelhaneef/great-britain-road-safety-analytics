-- Phase G: Independent Excel reconciliation
-- Road Safety Analytics Project
-- Scope: 2023–2025
-- Purpose: Compare MySQL results against independent
-- Excel calculations from raw STATS19 files.

USE road_analysis;

-- G7: Annual collision distribution by first road class
-- Grain: One record per collision
-- Denominator: Total recorded collisions in each year
-- Retain all categories, including missing-value codes.

SELECT
    collision_year,
    first_road_class,
    COUNT(*) AS collision_count,
    ROUND(
        100.0 * COUNT(*) /
        SUM(COUNT(*)) OVER (
            PARTITION BY collision_year
        ),
        2
    ) AS collision_percentage
FROM collisions
GROUP BY
    collision_year,
    first_road_class
ORDER BY
    collision_year,
    first_road_class;


-- G9.1: Independent annual severity reconciliation
-- Calculate counts and percentages directly in MySQL.
-- Collision and casualty denominators remain separate.

WITH severity_counts AS (

    SELECT
        'Collisions' AS dataset,
        collision_year,
        collision_severity AS severity_code,
        COUNT(*) AS record_count
    FROM collisions
    GROUP BY
        collision_year,
        collision_severity

    UNION ALL

    SELECT
        'Casualties' AS dataset,
        collision_year,
        casualty_severity AS severity_code,
        COUNT(*) AS record_count
    FROM casualties
    GROUP BY
        collision_year,
        casualty_severity

)

SELECT
    dataset,
    collision_year,
    severity_code,
    record_count,
    ROUND(
        100.0 * record_count /
        SUM(record_count) OVER (
            PARTITION BY dataset, collision_year
        ),
        2
    ) AS severity_percentage
FROM severity_counts
ORDER BY
    CASE
        WHEN dataset = 'Collisions' THEN 1
        ELSE 2
    END,
    collision_year,
    severity_code;


-- G9.2: Selected casualty-type reconciliation
-- Calculate percentages using all annual casualties
-- before filtering to the selected review codes.

WITH casualty_type_counts AS (

    SELECT
        collision_year,
        casualty_type,
        COUNT(*) AS casualty_count
    FROM casualties
    GROUP BY
        collision_year,
        casualty_type

),

casualty_type_percentages AS (

    SELECT
        collision_year,
        casualty_type,
        casualty_count,
        ROUND(
            100.0 * casualty_count /
            SUM(casualty_count) OVER (
                PARTITION BY collision_year
            ),
            2
        ) AS casualty_percentage
    FROM casualty_type_counts

)

SELECT
    collision_year,
    casualty_type,
    casualty_count,
    casualty_percentage
FROM casualty_type_percentages
WHERE casualty_type IN (23, 33, 90)
ORDER BY
    collision_year,
    casualty_type;