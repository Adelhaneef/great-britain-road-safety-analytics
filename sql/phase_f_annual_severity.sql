-- Phase F3: Annual KSI severity analysis
-- Source: road_analysis MySQL database
-- Period: 2023-2025
--
-- Purpose:
-- Compare annual casualty totals, KSI counts,
-- and KSI shares for the 10 validated candidates.
--
-- KSI = casualty_severity IN (1, 2)
-- Not exposure-adjusted.
-- Descriptive analysis only.


USE road_analysis;

-- Phase F3: Annual severity distribution.
-- Read-only query.
-- Calculates KSI share for each shortlisted combination.

SELECT
    co.road_type,
    co.speed_limit,
    co.light_conditions,
    co.collision_year,

    COUNT(*) AS total_casualties,

    SUM(
        CASE
            WHEN ca.casualty_severity IN (1, 2)
            THEN 1 ELSE 0
        END
    ) AS ksi_casualties,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN ca.casualty_severity IN (1, 2)
                THEN 1 ELSE 0
            END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS ksi_share_pct

FROM collisions co
INNER JOIN casualties ca
    ON co.collision_index = ca.collision_index

WHERE co.collision_year BETWEEN 2023 AND 2025
AND (
    co.road_type,
    co.speed_limit,
    co.light_conditions
) IN (
    (6, 30, 1),
    (6, 60, 1),
    (6, 30, 4),
    (6, 20, 1),
    (6, 60, 6),
    (6, 40, 1),
    (3, 70, 1),
    (6, 20, 4),
    (6, 50, 1),
    (3, 30, 1)
)

GROUP BY
    co.road_type,
    co.speed_limit,
    co.light_conditions,
    co.collision_year

ORDER BY
    co.road_type,
    co.speed_limit,
    co.light_conditions,
    co.collision_year;
