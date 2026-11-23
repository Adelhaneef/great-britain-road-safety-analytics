
USE road_analysis;

-- Phase F2: Investigation shortlist
-- Period: 2023-2025
-- Methodology commit: 4cb93b4
--
-- Screening:
-- At least 30 casualties in EACH study year.
-- Top 10 by total recorded KSI casualties.
--
-- KSI: casualty_severity IN (1, 2).
-- All category values are retained.
-- Not exposure-adjusted.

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

collision_data AS (
    SELECT
        co.collision_index,
        co.collision_year,
        co.road_type,
        co.speed_limit,
        co.light_conditions,
        cs.casualty_count,
        cs.ksi_count
    FROM collisions co
    INNER JOIN casualty_summary cs
        ON co.collision_index = cs.collision_index
    WHERE co.collision_year BETWEEN 2023 AND 2025
),

group_summary AS (
    SELECT
        road_type,
        speed_limit,
        light_conditions,

        COUNT(*) AS total_collisions,
        SUM(casualty_count) AS total_casualties,
        SUM(ksi_count) AS ksi_casualties,

        SUM(CASE WHEN collision_year = 2023
            THEN casualty_count ELSE 0 END)
            AS casualties_2023,

        SUM(CASE WHEN collision_year = 2024
            THEN casualty_count ELSE 0 END)
            AS casualties_2024,

        SUM(CASE WHEN collision_year = 2025
            THEN casualty_count ELSE 0 END)
            AS casualties_2025,

        SUM(CASE WHEN collision_year = 2023
            THEN ksi_count ELSE 0 END)
            AS ksi_2023,

        SUM(CASE WHEN collision_year = 2024
            THEN ksi_count ELSE 0 END)
            AS ksi_2024,

        SUM(CASE WHEN collision_year = 2025
            THEN ksi_count ELSE 0 END)
            AS ksi_2025

    FROM collision_data
    GROUP BY
        road_type,
        speed_limit,
        light_conditions
),

recurrence_summary AS (
    SELECT
        *,
        (
            CASE WHEN casualties_2023 >= 30
                THEN 1 ELSE 0 END
            +
            CASE WHEN casualties_2024 >= 30
                THEN 1 ELSE 0 END
            +
            CASE WHEN casualties_2025 >= 30
                THEN 1 ELSE 0 END
        ) AS recurrence_years
    FROM group_summary
),

eligible_candidates AS (
    SELECT
        *,
        ROUND(
            100.0 * ksi_casualties
            / NULLIF(total_casualties, 0),
            2
        ) AS ksi_share_pct
    FROM recurrence_summary
    WHERE recurrence_years = 3
),

ranked_candidates AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            ORDER BY
                ksi_casualties DESC,
                total_casualties DESC,
                road_type ASC,
                speed_limit ASC,
                light_conditions ASC
        ) AS screening_rank
    FROM eligible_candidates
)

SELECT
    screening_rank,
    CONCAT('F-', LPAD(screening_rank, 2, '0'))
        AS candidate_id,

    road_type,
    speed_limit,
    light_conditions,

    total_collisions,
    total_casualties,
    ksi_casualties,
    ksi_share_pct,

    casualties_2023,
    casualties_2024,
    casualties_2025,

    ksi_2023,
    ksi_2024,
    ksi_2025,

    recurrence_years,

    CASE
        WHEN road_type = -1
          OR speed_limit = -1
          OR light_conditions = -1
        THEN 'Exceptional -1 category; review required'
        ELSE 'Pending category and data-quality review'
    END AS data_quality_notes,

    'Not exposure-adjusted' AS exposure_status

FROM ranked_candidates
WHERE screening_rank <= 10
ORDER BY screening_rank;
