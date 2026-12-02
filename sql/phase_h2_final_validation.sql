
-- ============================================================
-- Phase H2.7.3: Final reporting layer validation
-- Project: Great Britain Road Safety Analytics
-- Database: road_analysis
-- Period: 2023-2025
--
-- Read-only validation.
-- Execute using the authorised setup account.
-- No analytical records are modified.
-- ============================================================

USE road_analysis;


-- ============================================================
-- CHECK 1: REPORTING OBJECT INVENTORY
-- ============================================================

SELECT
    TABLE_NAME,
    COUNT(*) AS column_count
FROM information_schema.COLUMNS
WHERE TABLE_SCHEMA = 'road_analysis'
  AND TABLE_NAME IN (
      'vw_pbi_collisions',
      'vw_pbi_casualties',
      'vw_pbi_district_recurrence',
      'vw_pbi_investigation_shortlist',
      'vw_pbi_investigation_annual'
  )
GROUP BY TABLE_NAME
ORDER BY TABLE_NAME;


-- ============================================================
-- CHECK 2: EXECUTIVE OVERVIEW CONTROLS
-- ============================================================

WITH collision_totals AS (
    SELECT
        collision_year,
        COUNT(*) AS total_collisions,
        SUM(collision_severity = 1)
            AS fatal_collisions,
        SUM(collision_severity = 2)
            AS serious_collisions,
        SUM(collision_severity = 3)
            AS slight_collisions
    FROM vw_pbi_collisions
    GROUP BY collision_year
),

casualty_totals AS (
    SELECT
        collision_year,
        COUNT(*) AS total_casualties,
        SUM(casualty_severity = 1)
            AS fatal_casualties,
        SUM(casualty_severity = 2)
            AS serious_casualties,
        SUM(casualty_severity = 3)
            AS slight_casualties,
        SUM(casualty_severity IN (1, 2))
            AS ksi_casualties
    FROM vw_pbi_casualties
    GROUP BY collision_year
)

SELECT
    c.collision_year,
    c.total_collisions,
    c.fatal_collisions,
    c.serious_collisions,
    c.slight_collisions,
    a.total_casualties,
    a.fatal_casualties,
    a.serious_casualties,
    a.slight_casualties,
    a.ksi_casualties,
    ROUND(
        100.0 * a.ksi_casualties
        / NULLIF(a.total_casualties, 0),
        2
    ) AS ksi_share_pct
FROM collision_totals AS c
INNER JOIN casualty_totals AS a
    ON c.collision_year = a.collision_year
ORDER BY c.collision_year;


-- ============================================================
-- CHECK 3: LINKED ROAD-CONTEXT RECONCILIATION
-- ============================================================

-- Compare the reporting views against the original
-- analytical tables for every speed-limit category.

WITH source_metrics AS (
    SELECT
        c.speed_limit,
        COUNT(DISTINCT c.collision_index)
            AS total_collisions,
        COUNT(*) AS total_casualties,
        SUM(a.casualty_severity IN (1, 2))
            AS ksi_casualties
    FROM collisions AS c
    INNER JOIN casualties AS a
        ON c.collision_index = a.collision_index
    GROUP BY c.speed_limit
),

reporting_metrics AS (
    SELECT
        c.speed_limit,
        COUNT(DISTINCT c.collision_index)
            AS total_collisions,
        COUNT(*) AS total_casualties,
        SUM(a.casualty_severity IN (1, 2))
            AS ksi_casualties
    FROM vw_pbi_collisions AS c
    INNER JOIN vw_pbi_casualties AS a
        ON c.collision_index = a.collision_index
    GROUP BY c.speed_limit
),

comparison_keys AS (
    SELECT speed_limit FROM source_metrics
    UNION
    SELECT speed_limit FROM reporting_metrics
)

SELECT
    k.speed_limit,
    v.total_collisions,
    v.total_casualties,
    v.ksi_casualties,
    ROUND(
        100.0 * v.ksi_casualties
        / NULLIF(v.total_casualties, 0),
        2
    ) AS ksi_share_pct,

    CASE
        WHEN s.speed_limit IS NOT NULL
         AND v.speed_limit IS NOT NULL
         AND s.total_collisions = v.total_collisions
         AND s.total_casualties = v.total_casualties
         AND s.ksi_casualties = v.ksi_casualties
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM comparison_keys AS k
LEFT JOIN source_metrics AS s
    ON k.speed_limit = s.speed_limit
LEFT JOIN reporting_metrics AS v
    ON k.speed_limit = v.speed_limit
ORDER BY k.speed_limit;


-- ============================================================
-- CHECK 4: DISTRICT-LEVEL RANK RECONCILIATION
-- ============================================================

-- Independently calculate annual district counts
-- using a direct collision-casualty join.
--
-- COUNT(DISTINCT collision_index) prevents
-- collision-count inflation.

WITH annual_source AS (
    SELECT
        c.local_authority_ons_district AS district_code,
        c.collision_year,
        COUNT(DISTINCT c.collision_index)
            AS total_collisions,
        COUNT(*) AS total_casualties,
        SUM(a.casualty_severity IN (1, 2))
            AS total_ksi
    FROM collisions AS c
    INNER JOIN casualties AS a
        ON c.collision_index = a.collision_index
    GROUP BY
        c.local_authority_ons_district,
        c.collision_year
),

ranked_source AS (
    SELECT
        annual_source.*,
        ROW_NUMBER() OVER (
            PARTITION BY collision_year
            ORDER BY total_ksi DESC, district_code ASC
        ) AS annual_rank
    FROM annual_source
),

source_summary AS (
    SELECT
        district_code,
        SUM(total_collisions) AS total_collisions,
        SUM(total_casualties) AS total_casualties,
        SUM(total_ksi) AS total_ksi,

        MAX(CASE WHEN collision_year = 2023
            THEN total_ksi END) AS ksi_2023,

        MAX(CASE WHEN collision_year = 2024
            THEN total_ksi END) AS ksi_2024,

        MAX(CASE WHEN collision_year = 2025
            THEN total_ksi END) AS ksi_2025,

        MAX(CASE WHEN collision_year = 2023
            THEN annual_rank END) AS rank_2023,

        MAX(CASE WHEN collision_year = 2024
            THEN annual_rank END) AS rank_2024,

        MAX(CASE WHEN collision_year = 2025
            THEN annual_rank END) AS rank_2025,

        SUM(annual_rank <= 20) AS years_in_top_20

    FROM ranked_source
    GROUP BY district_code
)

SELECT
    COUNT(*) AS compared_districts,

    SUM(v.district_code IS NULL)
        AS missing_districts,

    SUM(
        NOT (
            s.total_collisions <=> v.total_collisions
            AND s.total_casualties <=> v.total_casualties
            AND s.total_ksi <=> v.total_ksi
            AND s.ksi_2023 <=> v.ksi_2023
            AND s.ksi_2024 <=> v.ksi_2024
            AND s.ksi_2025 <=> v.ksi_2025
        )
    ) AS numerical_mismatches,

    SUM(
        NOT (
            s.rank_2023 <=> v.rank_2023
            AND s.rank_2024 <=> v.rank_2024
            AND s.rank_2025 <=> v.rank_2025
            AND s.years_in_top_20 <=> v.years_in_top_20
        )
    ) AS ranking_mismatches

FROM source_summary AS s
LEFT JOIN vw_pbi_district_recurrence AS v
    ON s.district_code = v.district_code;


-- ============================================================
-- CHECK 5: INVESTIGATION REPORTING INTEGRITY
-- ============================================================

WITH annual_totals AS (
    SELECT
        candidate_id,
        COUNT(*) AS annual_rows,
        COUNT(DISTINCT collision_year)
            AS distinct_years,
        SUM(total_casualties) AS total_casualties,
        SUM(ksi_casualties) AS total_ksi,
        MIN(total_casualties) AS minimum_annual_casualties
    FROM vw_pbi_investigation_annual
    GROUP BY candidate_id
)

SELECT
    COUNT(*) AS candidates,

    SUM(s.total_collisions)
        AS total_collisions,

    SUM(s.total_casualties)
        AS total_casualties,

    SUM(s.ksi_casualties)
        AS total_ksi,

    SUM(COALESCE(a.annual_rows, 0))
        AS annual_records,

    SUM(
        CASE
            WHEN a.annual_rows = 3
             AND a.distinct_years = 3
             AND a.minimum_annual_casualties >= 30
             AND s.recurrence_years = 3
            THEN 0 ELSE 1
        END
    ) AS eligibility_or_coverage_failures,

    SUM(
        NOT (
            s.total_casualties <=> a.total_casualties
            AND s.ksi_casualties <=> a.total_ksi
        )
    ) AS annual_total_mismatches,

    SUM(
        s.evidence_summary IS NULL
        OR s.investigation_hypothesis IS NULL
        OR s.follow_up_evidence IS NULL
        OR s.data_quality_notes IS NULL
        OR TRIM(s.evidence_summary) = ''
        OR TRIM(s.investigation_hypothesis) = ''
        OR TRIM(s.follow_up_evidence) = ''
        OR TRIM(s.data_quality_notes) = ''
    ) AS incomplete_interpretations

FROM vw_pbi_investigation_shortlist AS s
LEFT JOIN annual_totals AS a
    ON s.candidate_id = a.candidate_id;


-- ============================================================
-- END OF FINAL REPORTING VALIDATION
-- ============================================================
