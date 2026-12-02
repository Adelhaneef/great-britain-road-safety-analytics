
-- ============================================================
-- Phase H2.4.1: Power BI collision reporting view
-- Project: Great Britain Road Safety Analytics
-- Database: road_analysis
-- Study period: 2023-2025
-- ============================================================

USE road_analysis;

-- SOURCE REFERENCES
--
-- docs/phase_h_dashboard_blueprint.md
-- Section 4.1: FactCollisions schema contract
-- Section 5: Category definitions and mapping decisions
--
-- sql/phase_h2_category_mappings.sql
-- sql/phase_h2_district_lookup.sql
--
-- DESIGN RULES
--
-- 1. Preserve one row per collision.
-- 2. Preserve original identifiers and category codes.
-- 3. Use validated reference tables for readable labels.
-- 4. Use LEFT JOIN to preserve unmatched source records.
-- 5. Expose unexpected mappings as UNMAPPED.
-- 6. Import only the 18 required reporting fields.
-- 7. Do not modify the underlying analytical tables.


CREATE SQL SECURITY DEFINER VIEW vw_pbi_collisions AS

SELECT

    -- ========================================================
    -- ORIGINAL COLLISION ATTRIBUTES
    -- ========================================================

    c.collision_index,

    c.collision_year,

    c.`date`,

    c.day_of_week,

    c.collision_severity,

    c.road_type,

    c.speed_limit,

    c.light_conditions,

    c.local_authority_ons_district,


    -- ========================================================
    -- DERIVED TEMPORAL ATTRIBUTES
    -- ========================================================

    HOUR(c.`time`) AS collision_hour,

    CONCAT(
        LPAD(HOUR(c.`time`), 2, '0'),
        ':00–',
        LPAD(HOUR(c.`time`), 2, '0'),
        ':59'
    ) AS collision_hour_label,


    -- ========================================================
    -- CATEGORY REFERENCE LABELS
    -- ========================================================

    COALESCE(
        severity_map.category_label,
        'UNMAPPED'
    ) AS collision_severity_label,

    COALESCE(
        road_map.category_label,
        'UNMAPPED'
    ) AS road_type_label,

    COALESCE(
        speed_map.category_label,
        'UNMAPPED'
    ) AS speed_limit_label,

    speed_map.sort_order AS speed_limit_sort,

    COALESCE(
        light_map.category_label,
        'UNMAPPED'
    ) AS light_conditions_label,


    -- ========================================================
    -- GEOGRAPHIC REFERENCE LABELS
    -- ========================================================

    COALESCE(
        district_map.district_name,
        'UNMAPPED'
    ) AS district_name,

    COALESCE(
        district_map.district_display_label,
        CONCAT(
            'UNMAPPED (',
            COALESCE(
                c.local_authority_ons_district,
                'NULL'
            ),
            ')'
        )
    ) AS district_display_label


FROM collisions AS c


-- Collision severity reference

LEFT JOIN ref_pbi_category AS severity_map
    ON severity_map.category_field = 'collision_severity'
    AND severity_map.category_code = c.collision_severity


-- Road type reference

LEFT JOIN ref_pbi_category AS road_map
    ON road_map.category_field = 'road_type'
    AND road_map.category_code = c.road_type


-- Posted speed limit reference

LEFT JOIN ref_pbi_category AS speed_map
    ON speed_map.category_field = 'speed_limit'
    AND speed_map.category_code = c.speed_limit


-- Lighting condition reference

LEFT JOIN ref_pbi_category AS light_map
    ON light_map.category_field = 'light_conditions'
    AND light_map.category_code = c.light_conditions


-- District reference

LEFT JOIN ref_pbi_district AS district_map
    ON district_map.district_code =
       c.local_authority_ons_district;


-- ============================================================
-- END OF COLLISION REPORTING VIEW
-- ============================================================
