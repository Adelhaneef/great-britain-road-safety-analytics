
USE road_analysis;

-- Phase E6: Investigation Priorities
-- STATS19 collision and casualty records, 2023-2025.
--
-- These are descriptive investigation candidates,
-- not causal findings or exposure-adjusted risk rankings.
--
-- KSI = casualty_severity IN (1, 2).
--
-- Each casualty is aggregated to its collision first
-- to prevent inflated collision counts.

WITH casualty_summary AS (
    SELECT
        collision_index,
        COUNT(*) AS casualty_count,
        SUM(
            CASE
                WHEN casualty_severity IN (1, 2)
                THEN 1 ELSE 0
            END
        ) AS ksi_count
    FROM casualties
    GROUP BY collision_index
),

candidate_collisions AS (
    SELECT
        co.collision_index,
        co.collision_year,
        co.local_authority_ons_district,
        co.speed_limit,
        co.light_conditions,
        cs.casualty_count,
        cs.ksi_count
    FROM collisions co
    INNER JOIN casualty_summary cs
        ON co.collision_index = cs.collision_index
    WHERE co.road_type = 6
      AND (
            (co.speed_limit = 30
             AND co.light_conditions = 1)

         OR (co.speed_limit = 50
             AND co.light_conditions = 6)

         OR (co.speed_limit = 60
             AND co.light_conditions = 6)
      )
),

overall_baseline AS (
    SELECT
        COUNT(*) AS total_casualties,
        SUM(
            CASE
                WHEN casualty_severity IN (1, 2)
                THEN 1 ELSE 0
            END
        ) AS total_ksi
    FROM casualties
),

candidate_summary AS (
    SELECT
        speed_limit,
        light_conditions,
        COUNT(*) AS total_collisions,
        SUM(casualty_count) AS total_casualties,
        SUM(ksi_count) AS ksi_casualties,
        COUNT(DISTINCT local_authority_ons_district)
            AS districts_with_collisions,
        COUNT(
            DISTINCT CASE
                WHEN ksi_count > 0
                THEN local_authority_ons_district
            END
        ) AS districts_with_ksi,
        COUNT(DISTINCT collision_year)
            AS years_with_collisions
    FROM candidate_collisions
    GROUP BY speed_limit, light_conditions
)

SELECT
    s.speed_limit,
    CASE s.light_conditions
        WHEN 1 THEN 'Daylight'
        WHEN 6 THEN 'Darkness - no lighting'
    END AS lighting_description,
    s.total_collisions,
    s.total_casualties,
    s.ksi_casualties,
    ROUND(
        100.0 * s.ksi_casualties
        / NULLIF(s.total_casualties, 0),
        2
    ) AS ksi_share_pct,
    ROUND(
        100.0 * b.total_ksi
        / NULLIF(b.total_casualties, 0),
        2
    ) AS overall_ksi_share_pct,
    s.districts_with_collisions,
    s.districts_with_ksi,
    s.years_with_collisions
FROM candidate_summary s
CROSS JOIN overall_baseline b
ORDER BY s.speed_limit;
