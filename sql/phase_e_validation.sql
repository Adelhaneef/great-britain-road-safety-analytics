
-- ============================================================
-- ROAD SAFETY ANALYSIS PROJECT
-- PHASE E1: DATA VALIDATION
-- Source: DfT STATS19, 2023-2025
-- Database: road_analysis
-- ============================================================

USE road_analysis;

-- ============================================================
-- CHECK 1: TOTAL RECORD COUNTS
-- ============================================================

-- Question: Do the analytical tables contain the expected
-- number of collisions and casualties?
-- Grain: One summary row per entity.
-- Denominator: Not applicable; absolute record counts.
-- Expected: 306710 collisions and 389132 casualties.

SELECT
    'collisions' AS entity,
    COUNT(DISTINCT collision_index) AS actual_count,
    306710 AS expected_count,
    CASE
        WHEN COUNT(DISTINCT collision_index) = 306710
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status
FROM collisions

UNION ALL

SELECT
    'casualties' AS entity,
    COUNT(*) AS actual_count,
    389132 AS expected_count,
    CASE
        WHEN COUNT(*) = 389132
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status
FROM casualties;


-- ============================================================
-- CHECK 2: COLLISION COUNTS BY YEAR
-- ============================================================

-- Question: Do collision counts match the validated source
-- totals for each reporting year?
-- Grain: One result row per year.
-- Denominator: Not applicable; annual collision counts.

SELECT
    collision_year,
    COUNT(DISTINCT collision_index) AS actual_count,

    CASE collision_year
        WHEN 2023 THEN 104258
        WHEN 2024 THEN 100927
        WHEN 2025 THEN 101525
        ELSE NULL
    END AS expected_count,

    CASE
        WHEN collision_year = 2023
             AND COUNT(DISTINCT collision_index) = 104258
        THEN 'PASS'

        WHEN collision_year = 2024
             AND COUNT(DISTINCT collision_index) = 100927
        THEN 'PASS'

        WHEN collision_year = 2025
             AND COUNT(DISTINCT collision_index) = 101525
        THEN 'PASS'

        ELSE 'FAIL'
    END AS validation_status

FROM collisions
GROUP BY collision_year
ORDER BY collision_year;


-- ============================================================
-- CHECK 3: CASUALTY COUNTS BY YEAR
-- ============================================================

-- Question: Do casualty counts match the validated source
-- totals for each reporting year?
-- Grain: One result row per year.
-- Denominator: Not applicable; annual casualty counts.

SELECT
    collision_year,
    COUNT(*) AS actual_count,

    CASE collision_year
        WHEN 2023 THEN 132977
        WHEN 2024 THEN 128272
        WHEN 2025 THEN 127883
        ELSE NULL
    END AS expected_count,

    CASE
        WHEN collision_year = 2023
             AND COUNT(*) = 132977
        THEN 'PASS'

        WHEN collision_year = 2024
             AND COUNT(*) = 128272
        THEN 'PASS'

        WHEN collision_year = 2025
             AND COUNT(*) = 127883
        THEN 'PASS'

        ELSE 'FAIL'
    END AS validation_status

FROM casualties
GROUP BY collision_year
ORDER BY collision_year;


-- ============================================================
-- CHECK 4: COLLISION PRIMARY KEY UNIQUENESS
-- ============================================================

-- Question: Are any collision_index values duplicated?
-- Grain: One summary row for all collisions.
-- Denominator: All collision records.
-- Expected: 0 duplicate collision identifiers.

SELECT
    'collision_primary_key' AS validation_check,
    COUNT(*) AS duplicate_keys,
    CASE
        WHEN COUNT(*) = 0 THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status
FROM (
    SELECT
        collision_index
    FROM collisions
    GROUP BY collision_index
    HAVING COUNT(*) > 1
) AS duplicates;


-- ============================================================
-- CHECK 5: CASUALTY COMPOSITE KEY UNIQUENESS
-- ============================================================

-- Question: Are any casualty composite keys duplicated?
-- Grain: One summary row for all casualty keys.
-- Denominator: All casualty records.
-- Expected: 0 duplicate composite keys.

SELECT
    'casualty_composite_key' AS validation_check,
    COUNT(*) AS duplicate_keys,
    CASE
        WHEN COUNT(*) = 0 THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status
FROM (
    SELECT
        collision_index,
        casualty_reference
    FROM casualties
    GROUP BY
        collision_index,
        casualty_reference
    HAVING COUNT(*) > 1
) AS duplicates;


-- ============================================================
-- CHECK 6: UNMATCHED CASUALTIES
-- ============================================================

-- Question: Does every casualty reference an existing collision?
-- Grain: One summary row across all casualty records.
-- Denominator: All 389,132 casualty records.
-- Expected: 0 unmatched casualties.

SELECT
    'unmatched_casualties' AS validation_check,

    COUNT(*) AS unmatched_count,

    CASE
        WHEN COUNT(*) = 0 THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM casualties AS ca

LEFT JOIN collisions AS co
    ON ca.collision_index = co.collision_index

WHERE co.collision_index IS NULL;


-- ============================================================
-- CHECK 7: CASUALTY COUNT RECONCILIATION
-- ============================================================

-- Question: Does each collision's recorded casualty count
-- match the number of linked casualty records?
-- Grain: One summary row across all collisions.
-- Denominator: All 306,710 collision records.
-- Expected: 0 mismatches and 0 missing recorded counts.

WITH casualty_counts AS (
    SELECT
        collision_index,
        COUNT(*) AS actual_casualties
    FROM casualties
    GROUP BY collision_index
),

reconciliation AS (
    SELECT
        co.collision_index,
        co.number_of_casualties,
        COALESCE(ca.actual_casualties, 0) AS actual_casualties

    FROM collisions AS co

    LEFT JOIN casualty_counts AS ca
        ON co.collision_index = ca.collision_index
)

SELECT
    'casualty_count_reconciliation' AS validation_check,

    COUNT(DISTINCT collision_index) AS total_collisions,

    SUM(
        CASE
            WHEN number_of_casualties IS NULL
            THEN 1 ELSE 0
        END
    ) AS missing_recorded_counts,

    SUM(
        CASE
            WHEN number_of_casualties <> actual_casualties
            THEN 1 ELSE 0
        END
    ) AS mismatched_collisions,

    CASE
        WHEN
            SUM(CASE
                WHEN number_of_casualties IS NULL
                THEN 1 ELSE 0
            END) = 0

            AND

            SUM(CASE
                WHEN number_of_casualties <> actual_casualties
                THEN 1 ELSE 0
            END) = 0

            AND COUNT(DISTINCT collision_index) = 306710

        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM reconciliation;


-- ============================================================
-- CHECK 8: COLLISION DATE VALIDATION
-- ============================================================

-- Question: Are collision dates present, within the study
-- period, and consistent with collision_year?
-- Grain: One summary row across all collisions.
-- Denominator: All collision records (306710).

WITH date_checks AS (
    SELECT
        collision_index,
        CASE WHEN date IS NULL
            THEN 1 ELSE 0 END AS missing_date,
        CASE WHEN date IS NOT NULL
            AND (date < '2023-01-01'
                 OR date > '2025-12-31')
            THEN 1 ELSE 0 END AS outside_period,
        CASE WHEN date IS NOT NULL
            AND YEAR(date) <> collision_year
            THEN 1 ELSE 0 END AS year_mismatch
    FROM collisions
)
SELECT
    'collision_dates' AS validation_check,
    COUNT(DISTINCT collision_index) AS total_collisions,
    SUM(missing_date) AS missing_dates,
    SUM(outside_period) AS outside_period,
    SUM(year_mismatch) AS year_mismatches,
    CASE
        WHEN COUNT(DISTINCT collision_index) = 306710
         AND SUM(missing_date) = 0
         AND SUM(outside_period) = 0
         AND SUM(year_mismatch) = 0
        THEN 'PASS' ELSE 'FAIL'
    END AS validation_status
FROM date_checks;


-- ============================================================
-- CHECK 9: REPORTING YEAR CONSISTENCY
-- ============================================================

-- Question: Do casualty and collision years agree with
-- each other and their source years?
-- Grain: One summary row across all casualty records.
-- Denominator: All casualty records (389132).

WITH year_checks AS (
    SELECT
        ca.collision_index,
        CASE WHEN ca.collision_year <> co.collision_year
            THEN 1 ELSE 0 END AS cross_table_mismatch,
        CASE WHEN ca.source_year <> ca.collision_year
            THEN 1 ELSE 0 END AS casualty_source_mismatch,
        CASE WHEN co.source_year <> co.collision_year
            THEN 1 ELSE 0 END AS collision_source_mismatch
    FROM casualties ca
    INNER JOIN collisions co
        ON ca.collision_index = co.collision_index
)
SELECT
    'reporting_years' AS validation_check,
    COUNT(*) AS total_casualties,
    SUM(cross_table_mismatch) AS cross_table_mismatches,
    SUM(casualty_source_mismatch) AS casualty_source_mismatches,
    SUM(collision_source_mismatch) AS linked_collision_source_mismatches,
    CASE
        WHEN COUNT(*) = 389132
         AND SUM(cross_table_mismatch) = 0
         AND SUM(casualty_source_mismatch) = 0
         AND SUM(collision_source_mismatch) = 0
        THEN 'PASS' ELSE 'FAIL'
    END AS validation_status
FROM year_checks;


-- ============================================================
-- CHECK 10: COLLISION SEVERITY CODES
-- ============================================================

-- Question: Are collision severity codes valid?
-- Grain: One summary row across all collisions.
-- Denominator: All collision records (306710).
-- Valid codes: 1=Fatal, 2=Serious, 3=Slight.

SELECT
    'collision_severity' AS validation_check,
    COUNT(DISTINCT collision_index) AS total_collisions,
    SUM(CASE
        WHEN collision_severity IS NULL
          OR collision_severity NOT IN (1,2,3)
        THEN 1 ELSE 0
    END) AS invalid_codes,
    CASE
        WHEN COUNT(DISTINCT collision_index) = 306710
         AND SUM(CASE
             WHEN collision_severity IS NULL
               OR collision_severity NOT IN (1,2,3)
             THEN 1 ELSE 0 END) = 0
        THEN 'PASS' ELSE 'FAIL'
    END AS validation_status
FROM collisions;


-- ============================================================
-- CHECK 11: CASUALTY SEVERITY CODES
-- ============================================================

-- Question: Are casualty severity codes valid?
-- Grain: One summary row across all casualties.
-- Denominator: All casualty records (389132).

SELECT
    'casualty_severity' AS validation_check,
    COUNT(*) AS total_casualties,
    SUM(CASE
        WHEN casualty_severity IS NULL
          OR casualty_severity NOT IN (1,2,3)
        THEN 1 ELSE 0
    END) AS invalid_codes,
    CASE
        WHEN COUNT(*) = 389132
         AND SUM(CASE
             WHEN casualty_severity IS NULL
               OR casualty_severity NOT IN (1,2,3)
             THEN 1 ELSE 0 END) = 0
        THEN 'PASS' ELSE 'FAIL'
    END AS validation_status
FROM casualties;


-- ============================================================
-- CHECK 12: ROAD TYPE CODES
-- ============================================================

-- Question: Are road types documented STATS19 codes?
-- Grain: One summary row across all collisions.
-- Denominator: All collision records (306710).
-- Code 9=Unknown; -1=Missing/out of range.

SELECT
    'road_type' AS validation_check,
    COUNT(DISTINCT collision_index) AS total_collisions,
    SUM(CASE
        WHEN road_type IS NULL
          OR road_type NOT IN (1,2,3,6,7,9,12,-1)
        THEN 1 ELSE 0
    END) AS invalid_codes,
    CASE
        WHEN COUNT(DISTINCT collision_index) = 306710
         AND SUM(CASE
             WHEN road_type IS NULL
               OR road_type NOT IN (1,2,3,6,7,9,12,-1)
             THEN 1 ELSE 0 END) = 0
        THEN 'PASS' ELSE 'FAIL'
    END AS validation_status
FROM collisions;


-- ============================================================
-- CHECK 13: SPEED LIMIT CODES
-- ============================================================

-- Question: Are speed limits within documented values?
-- Grain: One summary row across all collisions.
-- Denominator: All collision records (306710).
-- -1=Missing/out of range; 99=Unknown.

SELECT
    'speed_limit' AS validation_check,
    COUNT(DISTINCT collision_index) AS total_collisions,
    SUM(CASE
        WHEN speed_limit IS NULL
          OR speed_limit NOT IN (20,30,40,50,60,70,-1,99)
        THEN 1 ELSE 0
    END) AS invalid_codes,
    CASE
        WHEN COUNT(DISTINCT collision_index) = 306710
         AND SUM(CASE
             WHEN speed_limit IS NULL
               OR speed_limit NOT IN (20,30,40,50,60,70,-1,99)
             THEN 1 ELSE 0 END) = 0
        THEN 'PASS' ELSE 'FAIL'
    END AS validation_status
FROM collisions;


-- ============================================================
-- CHECK 14: LIGHT CONDITION CODES
-- ============================================================

-- Question: Are light-condition codes documented?
-- Grain: One summary row across all collisions.
-- Denominator: All collision records (306710).
-- -1=Missing/out of range.

SELECT
    'light_conditions' AS validation_check,
    COUNT(DISTINCT collision_index) AS total_collisions,
    SUM(CASE
        WHEN light_conditions IS NULL
          OR light_conditions NOT IN (1,4,5,6,7,-1)
        THEN 1 ELSE 0
    END) AS invalid_codes,
    CASE
        WHEN COUNT(DISTINCT collision_index) = 306710
         AND SUM(CASE
             WHEN light_conditions IS NULL
               OR light_conditions NOT IN (1,4,5,6,7,-1)
             THEN 1 ELSE 0 END) = 0
        THEN 'PASS' ELSE 'FAIL'
    END AS validation_status
FROM collisions;


-- ============================================================
-- CHECK 15: CASUALTY TYPE CODES
-- ============================================================

-- Question: Are casualty types recognised by the reference
-- documentation, including known exceptions?
-- Grain: One summary row across all casualties.
-- Denominator: All casualty records (389132).
--
-- Code 33 is present in the historical conversion worksheet
-- but absent from the main casualty-type code list.
-- Code 23 has conflicting descriptions.
-- Therefore this check tests recognition, NOT whether
-- every road-user label has been conclusively resolved.

WITH type_checks AS (
    SELECT
        casualty_type,
        CASE
            WHEN casualty_type IS NULL
              OR casualty_type NOT IN (
                -1,0,1,2,3,4,5,8,9,10,11,
                16,17,18,19,20,21,22,23,
                33,90,97,98,99,
                103,104,105,106,108,109,110,113
              )
            THEN 1 ELSE 0
        END AS unrecognised_code,
        CASE
            WHEN casualty_type IN (23,33)
            THEN 1 ELSE 0
        END AS classification_ambiguous
    FROM casualties
)
SELECT
    'casualty_type' AS validation_check,
    COUNT(*) AS total_casualties,
    SUM(unrecognised_code) AS unrecognised_codes,
    SUM(classification_ambiguous) AS ambiguous_classification_rows,
    CASE
        WHEN COUNT(*) <> 389132
          OR SUM(unrecognised_code) > 0
        THEN 'FAIL'
        WHEN SUM(classification_ambiguous) > 0
        THEN 'REVIEW'
        ELSE 'PASS'
    END AS validation_status
FROM type_checks;


-- ============================================================
-- CHECK 16: COORDINATE QUALITY
-- ============================================================

-- Question: How many collisions have incomplete or
-- geographically implausible coordinates?
-- Grain: One summary row across all collisions.
-- Denominator: All collision records (306710).
-- Bounds are approximate GB screening bounds,
-- not an authoritative geographical boundary.
-- Known baseline: 14 incomplete coordinate pairs.

WITH coordinate_checks AS (
    SELECT
        collision_index,
        CASE
            WHEN latitude IS NULL OR longitude IS NULL
            THEN 1 ELSE 0
        END AS incomplete_coordinates,
        CASE
            WHEN latitude IS NOT NULL
             AND longitude IS NOT NULL
             AND NOT (
                latitude BETWEEN 49.5 AND 61.0
                AND longitude BETWEEN -9.0 AND 2.5
             )
            THEN 1 ELSE 0
        END AS outside_approximate_bounds
    FROM collisions
)
SELECT
    'coordinate_quality' AS validation_check,
    COUNT(DISTINCT collision_index) AS total_collisions,
    SUM(incomplete_coordinates) AS incomplete_coordinates,
    SUM(outside_approximate_bounds) AS outside_bounds,
    CASE
        WHEN COUNT(DISTINCT collision_index) = 306710
         AND SUM(incomplete_coordinates) = 14
         AND SUM(outside_approximate_bounds) = 0
        THEN 'PASS' ELSE 'FAIL'
    END AS validation_status
FROM coordinate_checks;


-- ============================================================
-- CHECK 17: REQUIRED REPORTING YEARS
-- ============================================================

-- Question: Are all three required reporting years present
-- with their previously validated collision counts?
-- Grain: One result row per expected reporting year.
-- Denominator: Not applicable; annual collision counts.
-- A missing year must explicitly return FAIL.

WITH expected_years AS (
    SELECT 2023 AS expected_year, 104258 AS expected_count
    UNION ALL
    SELECT 2024, 100927
    UNION ALL
    SELECT 2025, 101525
),
actual_years AS (
    SELECT
        collision_year,
        COUNT(DISTINCT collision_index) AS actual_count
    FROM collisions
    GROUP BY collision_year
)
SELECT
    e.expected_year,
    e.expected_count,
    COALESCE(a.actual_count, 0) AS actual_count,
    CASE
        WHEN COALESCE(a.actual_count, 0) = e.expected_count
        THEN 'PASS' ELSE 'FAIL'
    END AS validation_status
FROM expected_years e
LEFT JOIN actual_years a
    ON e.expected_year = a.collision_year
ORDER BY e.expected_year;
