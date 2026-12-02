
-- ============================================================
-- Phase H2.5: Power BI district recurrence reporting view
-- Project: Great Britain Road Safety Analytics
-- Database: road_analysis
-- Study period: 2023-2025
-- ============================================================

USE road_analysis;

-- SOURCE REFERENCES
--
-- sql/phase_e_geography.sql
-- Queries 5-8 and 10
--
-- docs/phase_e5_geography.md
-- docs/phase_h_dashboard_blueprint.md
-- Section 4.4 and Appendix A.4
--
-- METHODOLOGY
--
-- 1. Aggregate casualties to collision grain before joining.
-- 2. Aggregate collision and casualty counts by year and district.
-- 3. Rank districts by annual recorded KSI casualties.
-- 4. Resolve ties by ascending district code.
-- 5. Use ROW_NUMBER to retain exactly 20 top positions per year.
-- 6. Count annual top-20 appearances for each district code.
-- 7. Preserve all observed district codes.
-- 8. Preserve NULL for absent district-year combinations.
-- 9. Enrich district names using the validated reference lookup.
--
-- Recurrence is repeated appearance in annual district rankings.
-- It is not repeated collisions at the same physical location.
-- Counts are not exposure-adjusted risk measures.


CREATE SQL SECURITY DEFINER VIEW
    vw_pbi_district_recurrence AS

WITH casualty_summary AS (

    -- One row per collision.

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

annual_counts AS (

    -- One row per year and recorded district code.

    SELECT
        c.collision_year,

        c.local_authority_ons_district
            AS district_code,

        COUNT(*) AS total_collisions,

        SUM(
            COALESCE(a.casualty_count, 0)
        ) AS total_casualties,

        SUM(
            COALESCE(a.ksi_count, 0)
        ) AS ksi_casualties

    FROM collisions AS c

    LEFT JOIN casualty_summary AS a
        ON c.collision_index = a.collision_index

    GROUP BY
        c.collision_year,
        c.local_authority_ons_district
),

ranked AS (

    -- Original Phase E5 annual ranking methodology.

    SELECT
        collision_year,
        district_code,
        total_collisions,
        total_casualties,
        ksi_casualties,

        ROW_NUMBER() OVER (
            PARTITION BY collision_year
            ORDER BY
                ksi_casualties DESC,
                district_code ASC
        ) AS annual_rank

    FROM annual_counts
),

district_summary AS (

    -- Pivot annual results into one row per district code.

    SELECT
        district_code,

        SUM(total_collisions)
            AS total_collisions,

        SUM(total_casualties)
            AS total_casualties,

        SUM(ksi_casualties)
            AS total_ksi,

        MAX(
            CASE
                WHEN collision_year = 2023
                THEN ksi_casualties
            END
        ) AS ksi_2023,

        MAX(
            CASE
                WHEN collision_year = 2024
                THEN ksi_casualties
            END
        ) AS ksi_2024,

        MAX(
            CASE
                WHEN collision_year = 2025
                THEN ksi_casualties
            END
        ) AS ksi_2025,

        MAX(
            CASE
                WHEN collision_year = 2023
                THEN annual_rank
            END
        ) AS rank_2023,

        MAX(
            CASE
                WHEN collision_year = 2024
                THEN annual_rank
            END
        ) AS rank_2024,

        MAX(
            CASE
                WHEN collision_year = 2025
                THEN annual_rank
            END
        ) AS rank_2025,

        SUM(
            CASE
                WHEN annual_rank <= 20
                THEN 1 ELSE 0
            END
        ) AS years_in_top_20

    FROM ranked

    GROUP BY district_code
)

-- Final reporting output: exactly 13 columns.

SELECT
    s.district_code,

    COALESCE(
        d.district_name,
        'UNMAPPED'
    ) AS district_name,

    COALESCE(
        d.district_display_label,
        CONCAT(
            'UNMAPPED (',
            COALESCE(s.district_code, 'NULL'),
            ')'
        )
    ) AS district_display_label,

    s.total_collisions,
    s.total_casualties,
    s.total_ksi,

    s.ksi_2023,
    s.ksi_2024,
    s.ksi_2025,

    s.rank_2023,
    s.rank_2024,
    s.rank_2025,

    s.years_in_top_20

FROM district_summary AS s

LEFT JOIN ref_pbi_district AS d
    ON s.district_code = d.district_code;


-- ============================================================
-- END OF DISTRICT RECURRENCE REPORTING VIEW
-- ============================================================
