
-- ============================================================
-- Phase H2.4.3: Power BI casualty reporting view
-- Project: Great Britain Road Safety Analytics
-- Database: road_analysis
-- Study period: 2023-2025
-- ============================================================

USE road_analysis;

-- SOURCE REFERENCES
--
-- docs/phase_h_dashboard_blueprint.md
-- Section 4.2: FactCasualties schema contract
-- Section 5: Category definitions and mapping decisions
-- Appendix A.2: Revised road-user reconciliation controls
--
-- docs/phase_g_validation_report.md
-- sql/phase_h2_category_mappings.sql
--
-- DESIGN RULES
--
-- 1. Preserve one row per casualty.
-- 2. Preserve original casualty identifiers and category codes.
-- 3. Preserve recorded casualty severity.
-- 4. Reuse validated category and road-user mappings.
-- 5. Expose unexpected mappings as UNMAPPED.
-- 6. Do not duplicate collision-level attributes.
-- 7. Do not modify underlying analytical tables.
--
-- CLASSIFICATION DECISIONS
--
-- Code 23: Electric motorcycle, Motorcyclists.
-- Code 33: Personal Powered Transporter.
-- Code 90: Other vehicle occupant, Other or unknown.
--
-- These mappings follow the revised H1 classification.
-- Earlier Phase E and Phase G artifacts remain unchanged.


CREATE SQL SECURITY DEFINER VIEW vw_pbi_casualties AS

SELECT

    -- ========================================================
    -- ORIGINAL CASUALTY ATTRIBUTES
    -- ========================================================

    c.collision_index,

    c.casualty_reference,

    c.collision_year,

    c.casualty_severity,

    c.casualty_type,


    -- ========================================================
    -- CATEGORY REFERENCE LABELS
    -- ========================================================

    COALESCE(
        severity_map.category_label,
        'UNMAPPED'
    ) AS casualty_severity_label,

    COALESCE(
        type_map.category_label,
        'UNMAPPED'
    ) AS casualty_type_label,


    -- ========================================================
    -- REVISED ROAD-USER CLASSIFICATION
    -- ========================================================

    COALESCE(
        type_map.road_user_group,
        'UNMAPPED'
    ) AS road_user_group


FROM casualties AS c


-- Recorded casualty severity reference

LEFT JOIN ref_pbi_category AS severity_map
    ON severity_map.category_field = 'casualty_severity'
    AND severity_map.category_code = c.casualty_severity


-- Casualty type and road-user classification reference

LEFT JOIN ref_pbi_category AS type_map
    ON type_map.category_field = 'casualty_type'
    AND type_map.category_code = c.casualty_type;


-- ============================================================
-- END OF CASUALTY REPORTING VIEW
-- ============================================================
