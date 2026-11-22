
USE road_analysis;

-- QUERY 1: Inspect available geographic columns

SELECT
    table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'road_analysis'
  AND table_name IN ('collisions', 'casualties')
  AND (
      column_name LIKE '%authority%'
      OR column_name LIKE '%district%'
      OR column_name LIKE '%latitude%'
      OR column_name LIKE '%longitude%'
      OR column_name LIKE '%easting%'
      OR column_name LIKE '%northing%'
      OR column_name LIKE '%lsoa%'
      OR column_name LIKE '%police_force%'
  )
ORDER BY table_name, ordinal_position;


-- QUERY 2: Inspect geographic field completeness

SELECT
    COUNT(*) AS total_collisions,

    SUM(CASE
        WHEN latitude IS NULL OR longitude IS NULL
        THEN 1 ELSE 0
    END) AS missing_coordinate_pairs,

    COUNT(DISTINCT local_authority_ons_district)
        AS distinct_ons_district_codes,

    SUM(CASE
        WHEN local_authority_ons_district = 'EHEATHROW'
        THEN 1 ELSE 0
    END) AS heathrow_code_rows

FROM collisions;


-- QUERY 3: Identify highest-count district codes

SELECT
    local_authority_ons_district,
    COUNT(*) AS total_collisions,

    SUM(CASE
        WHEN collision_severity IN (1, 2)
        THEN 1 ELSE 0
    END) AS fatal_or_serious_collisions

FROM collisions
GROUP BY local_authority_ons_district
ORDER BY total_collisions DESC
LIMIT 20;


-- QUERY 4: Geographic data quality by year

SELECT
    collision_year,
    COUNT(*) AS total_collisions,

    SUM(CASE
        WHEN latitude IS NULL OR longitude IS NULL
        THEN 1 ELSE 0
    END) AS missing_coordinates,

    SUM(CASE
        WHEN local_authority_ons_district = 'EHEATHROW'
        THEN 1 ELSE 0
    END) AS heathrow_code_rows

FROM collisions
GROUP BY collision_year
ORDER BY collision_year;



-- ============================================================
-- PHASE E5: GEOGRAPHIC CONCENTRATION AND RECURRENCE
-- QUERIES 5-10
-- ============================================================

USE road_analysis;


-- ============================================================
-- QUERY 5: DISTRICTS WITH HIGHEST KSI CASUALTY COUNTS
-- ============================================================

-- Grain: One row per ONS district code.
-- KSI share denominator: Casualties in that district.
-- Codes are retained exactly as recorded.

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
    co.local_authority_ons_district AS district_code,
    COUNT(*) AS total_collisions,
    SUM(COALESCE(ca.casualty_count, 0))
        AS total_casualties,
    SUM(COALESCE(ca.ksi_count, 0))
        AS ksi_casualties,
    ROUND(
        100.0 * SUM(COALESCE(ca.ksi_count, 0))
        / NULLIF(
            SUM(COALESCE(ca.casualty_count, 0)), 0
        ),
        2
    ) AS ksi_share_pct
FROM collisions co
LEFT JOIN casualty_summary ca
    ON co.collision_index = ca.collision_index
GROUP BY co.local_authority_ons_district
ORDER BY ksi_casualties DESC, district_code
LIMIT 20;


-- ============================================================
-- QUERY 6: ANNUAL DISTRICT-LEVEL COUNTS
-- ============================================================

-- Grain: One row per year and district code.
-- Preserves EHEATHROW as a separate code.
-- Does not calculate exposure-adjusted risk.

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
    co.collision_year,
    co.local_authority_ons_district AS district_code,
    COUNT(*) AS total_collisions,
    SUM(COALESCE(ca.casualty_count, 0))
        AS total_casualties,
    SUM(COALESCE(ca.ksi_count, 0))
        AS ksi_casualties
FROM collisions co
LEFT JOIN casualty_summary ca
    ON co.collision_index = ca.collision_index
GROUP BY
    co.collision_year,
    co.local_authority_ons_district
ORDER BY
    co.collision_year,
    ksi_casualties DESC,
    district_code;


-- ============================================================
-- QUERY 7: RECURRING TOP-20 DISTRICTS BY ANNUAL KSI COUNT
-- ============================================================

-- Rank district codes separately within each year.
-- Count how many years each code appeared in the top 20.
-- Recurrence means repeated high recorded counts,
-- not repeated collisions at the same road location.
-- EHEATHROW remains identifiable in the results.

WITH casualty_summary AS (
    SELECT
        collision_index,
        SUM(CASE WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END) AS ksi_count
    FROM casualties
    GROUP BY collision_index
),
annual_counts AS (
    SELECT
        co.collision_year,
        co.local_authority_ons_district AS district_code,
        COUNT(*) AS total_collisions,
        SUM(COALESCE(ca.ksi_count, 0))
            AS ksi_casualties
    FROM collisions co
    LEFT JOIN casualty_summary ca
        ON co.collision_index = ca.collision_index
    GROUP BY
        co.collision_year,
        co.local_authority_ons_district
),
ranked AS (
    SELECT
        annual_counts.*,
        ROW_NUMBER() OVER (
            PARTITION BY collision_year
            ORDER BY ksi_casualties DESC, district_code
        ) AS annual_rank
    FROM annual_counts
)
SELECT
    district_code,
    SUM(CASE WHEN annual_rank <= 20
        THEN 1 ELSE 0 END) AS years_in_top_20,
    SUM(ksi_casualties) AS three_year_ksi,
    SUM(total_collisions) AS three_year_collisions,
    GROUP_CONCAT(
        CASE WHEN annual_rank <= 20
            THEN collision_year END
        ORDER BY collision_year
        SEPARATOR ', '
    ) AS top_20_years
FROM ranked
GROUP BY district_code
HAVING years_in_top_20 > 0
ORDER BY
    years_in_top_20 DESC,
    three_year_ksi DESC,
    district_code;


-- ============================================================
-- QUERY 8: DISTRICT CONCENTRATION
-- ============================================================

-- What share of recorded collisions and KSI casualties
-- is concentrated in the 10 highest-KSI districts?
-- The top 10 are selected by KSI casualty count.
-- This is not a geographic risk rate.

WITH casualty_summary AS (
    SELECT
        collision_index,
        SUM(CASE WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END) AS ksi_count
    FROM casualties
    GROUP BY collision_index
),
district_counts AS (
    SELECT
        co.local_authority_ons_district AS district_code,
        COUNT(*) AS total_collisions,
        SUM(COALESCE(ca.ksi_count, 0))
            AS ksi_casualties
    FROM collisions co
    LEFT JOIN casualty_summary ca
        ON co.collision_index = ca.collision_index
    GROUP BY co.local_authority_ons_district
),
ranked AS (
    SELECT
        district_counts.*,
        ROW_NUMBER() OVER (
            ORDER BY ksi_casualties DESC, district_code
        ) AS ksi_rank
    FROM district_counts
)
SELECT
    COUNT(*) AS district_categories,
    SUM(CASE WHEN ksi_rank <= 10
        THEN total_collisions ELSE 0 END)
        AS top_10_collisions,
    ROUND(
        100.0 * SUM(CASE WHEN ksi_rank <= 10
            THEN total_collisions ELSE 0 END)
        / NULLIF(SUM(total_collisions), 0),
        2
    ) AS top_10_collision_share_pct,
    SUM(CASE WHEN ksi_rank <= 10
        THEN ksi_casualties ELSE 0 END)
        AS top_10_ksi,
    ROUND(
        100.0 * SUM(CASE WHEN ksi_rank <= 10
            THEN ksi_casualties ELSE 0 END)
        / NULLIF(SUM(ksi_casualties), 0),
        2
    ) AS top_10_ksi_share_pct
FROM ranked;


-- ============================================================
-- QUERY 9: GEOGRAPHIC QUALITY CHECKS
-- ============================================================

-- Check coordinate completeness and district-code format.
-- EHEATHROW is expected to be flagged as nonstandard.
-- This is a format check, not an authoritative lookup
-- of whether every ONS district code is valid.

SELECT
    COUNT(*) AS total_collisions,

    SUM(CASE
        WHEN latitude IS NULL OR longitude IS NULL
        THEN 1 ELSE 0 END) AS missing_coordinate_pairs,

    SUM(CASE
        WHEN local_authority_ons_district IS NULL
          OR TRIM(local_authority_ons_district) = ''
        THEN 1 ELSE 0 END) AS missing_district_codes,

    SUM(CASE
        WHEN local_authority_ons_district = 'EHEATHROW'
        THEN 1 ELSE 0 END) AS heathrow_rows,

    SUM(CASE
        WHEN local_authority_ons_district IS NOT NULL
         AND local_authority_ons_district
             NOT REGEXP '^[A-Z][0-9]{8}$'
        THEN 1 ELSE 0 END) AS nonstandard_format_rows

FROM collisions;


-- ============================================================
-- QUERY 10: GEOGRAPHIC RECONCILIATION
-- ============================================================

-- Independently reconcile all district categories.
-- Expected:
-- Collisions = 306710
-- Casualties = 389132
-- KSI casualties = 84592
-- Includes nonstandard and missing district categories.

WITH casualty_summary AS (
    SELECT
        collision_index,
        COUNT(*) AS casualty_count,
        SUM(CASE WHEN casualty_severity IN (1,2)
            THEN 1 ELSE 0 END) AS ksi_count
    FROM casualties
    GROUP BY collision_index
),
district_counts AS (
    SELECT
        co.local_authority_ons_district AS district_code,
        COUNT(*) AS total_collisions,
        SUM(COALESCE(ca.casualty_count, 0))
            AS total_casualties,
        SUM(COALESCE(ca.ksi_count, 0))
            AS ksi_casualties
    FROM collisions co
    LEFT JOIN casualty_summary ca
        ON co.collision_index = ca.collision_index
    GROUP BY co.local_authority_ons_district
)
SELECT
    COUNT(*) AS district_categories,
    SUM(total_collisions) AS total_collisions,
    SUM(total_casualties) AS total_casualties,
    SUM(ksi_casualties) AS total_ksi,
    CASE
        WHEN SUM(total_collisions) = 306710
         AND SUM(total_casualties) = 389132
         AND SUM(ksi_casualties) = 84592
        THEN 'PASS'
        ELSE 'FAIL'
    END AS reconciliation_status
FROM district_counts;
