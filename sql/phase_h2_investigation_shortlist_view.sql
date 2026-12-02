
-- ============================================================
-- Phase H2.6.3: Investigation shortlist reporting view
-- Project: Great Britain Road Safety Analytics
-- Database: road_analysis
-- Study period: 2023-2025
-- ============================================================

USE road_analysis;

-- SOURCE REFERENCES
--
-- sql/phase_f_investigation_shortlist.sql
-- docs/phase_f_screening_methodology.md
-- docs/phase_f_shortlist_validation.md
-- docs/phase_f_final_validation.md
-- docs/phase_h_dashboard_blueprint.md
-- sql/phase_e_validation.sql
--
-- Original screening methodology commit: 4cb93b4
--
-- Eligibility:
-- At least 30 recorded casualties in EACH study year.
--
-- Ranking:
-- Total KSI descending, total casualties descending,
-- road type ascending, speed limit ascending,
-- light conditions ascending.
--
-- Select the top 10 eligible configurations.
-- No exceptional categories are excluded before screening.
--
-- Counts are not exposure-adjusted.
-- Interpretations are hypotheses, not causal findings.


CREATE SQL SECURITY DEFINER VIEW
    vw_pbi_investigation_shortlist AS

WITH casualty_summary AS (

    -- Aggregate casualties to collision grain.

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

    -- One row per collision.
    -- Preserve original configuration and geographic fields.

    SELECT
        c.collision_index,
        c.collision_year,
        c.road_type,
        c.speed_limit,
        c.light_conditions,
        c.latitude,
        c.longitude,
        c.local_authority_ons_district,

        a.casualty_count,
        a.ksi_count

    FROM collisions AS c

    INNER JOIN casualty_summary AS a
        ON c.collision_index = a.collision_index

    WHERE c.collision_year BETWEEN 2023 AND 2025
),

group_summary AS (

    -- One row per road configuration.

    SELECT
        road_type,
        speed_limit,
        light_conditions,

        COUNT(*) AS total_collisions,

        SUM(casualty_count)
            AS total_casualties,

        SUM(ksi_count)
            AS ksi_casualties,


        -- Annual casualty counts for eligibility.

        SUM(
            CASE
                WHEN collision_year = 2023
                THEN casualty_count ELSE 0
            END
        ) AS casualties_2023,

        SUM(
            CASE
                WHEN collision_year = 2024
                THEN casualty_count ELSE 0
            END
        ) AS casualties_2024,

        SUM(
            CASE
                WHEN collision_year = 2025
                THEN casualty_count ELSE 0
            END
        ) AS casualties_2025,


        -- Geographic quality checks.
        -- Reuse original approximate coordinate bounds.

        SUM(
            CASE
                WHEN latitude IS NULL
                  OR longitude IS NULL
                THEN 1 ELSE 0
            END
        ) AS missing_coordinates,

        SUM(
            CASE
                WHEN latitude IS NOT NULL
                 AND longitude IS NOT NULL
                 AND NOT (
                    latitude BETWEEN 49.5 AND 61.0
                    AND longitude BETWEEN -9.0 AND 2.5
                 )
                THEN 1 ELSE 0
            END
        ) AS outside_approximate_bounds,

        SUM(
            CASE
                WHEN local_authority_ons_district
                    = 'EHEATHROW'
                THEN 1 ELSE 0
            END
        ) AS heathrow_records,

        COUNT(
            DISTINCT local_authority_ons_district
        ) AS distinct_district_codes

    FROM collision_data

    GROUP BY
        road_type,
        speed_limit,
        light_conditions
),

recurrence_summary AS (

    SELECT
        group_summary.*,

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
        recurrence_summary.*

    FROM recurrence_summary

    WHERE recurrence_years = 3
),

ranked_candidates AS (

    -- Preserve original Phase F deterministic ranking.

    SELECT
        eligible_candidates.*,

        ROW_NUMBER() OVER (
            ORDER BY
                ksi_casualties DESC,
                total_casualties DESC,
                road_type ASC,
                speed_limit ASC,
                light_conditions ASC
        ) AS screening_rank

    FROM eligible_candidates
),

shortlisted AS (

    SELECT
        ranked_candidates.*,

        CONVERT(
            CONCAT(
                'F-',
                LPAD(screening_rank, 2, '0')
            )
            USING utf8mb4
        ) COLLATE utf8mb4_0900_ai_ci
            AS candidate_id

    FROM ranked_candidates

    WHERE screening_rank <= 10
)

-- ============================================================
-- FINAL REPORTING OUTPUT: 22 COLUMNS
-- ============================================================

SELECT

    -- Candidate identity

    s.candidate_id,

    s.screening_rank,


    -- Recorded configuration

    s.road_type,

    COALESCE(
        r.category_label,
        'UNMAPPED'
    ) AS road_type_label,

    s.speed_limit,

    s.light_conditions,

    COALESCE(
        l.category_label,
        'UNMAPPED'
    ) AS light_conditions_label,

    CONCAT(
        COALESCE(r.category_label, 'UNMAPPED'),
        ' / ',
        COALESCE(p.category_label, 'UNMAPPED'),
        ' / ',
        COALESCE(l.category_label, 'UNMAPPED')
    ) AS candidate_display_label,


    -- Numerical evidence

    s.total_collisions,

    s.total_casualties,

    s.ksi_casualties,

    CAST(
        CAST(s.ksi_casualties AS DECIMAL(24, 12))
        / NULLIF(s.total_casualties, 0)
        AS DECIMAL(18, 10)
    ) AS ksi_share,

    s.recurrence_years,


    -- Geographic quality observations

    s.missing_coordinates,

    s.outside_approximate_bounds,

    s.heathrow_records,

    s.distinct_district_codes,


    -- Exposure limitation

    'Not exposure-adjusted' AS exposure_status,


    -- Reviewed candidate interpretations

    i.evidence_summary,

    i.investigation_hypothesis,

    i.follow_up_evidence,

    i.data_quality_notes


FROM shortlisted AS s


LEFT JOIN ref_pbi_category AS r
    ON r.category_field = 'road_type'
    AND r.category_code = s.road_type


LEFT JOIN ref_pbi_category AS p
    ON p.category_field = 'speed_limit'
    AND p.category_code = s.speed_limit


LEFT JOIN ref_pbi_category AS l
    ON l.category_field = 'light_conditions'
    AND l.category_code = s.light_conditions


-- Match identity AND configuration.
-- A changed candidate must not inherit outdated text.

LEFT JOIN ref_pbi_investigation AS i
    ON i.candidate_id = s.candidate_id
    AND i.road_type = s.road_type
    AND i.speed_limit = s.speed_limit
    AND i.light_conditions = s.light_conditions;


-- ============================================================
-- END OF INVESTIGATION SHORTLIST REPORTING VIEW
-- ============================================================
