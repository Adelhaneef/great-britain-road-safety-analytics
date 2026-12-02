
-- ============================================================
-- Phase H2.6.4: Investigation annual reporting view
-- Project: Great Britain Road Safety Analytics
-- Database: road_analysis
-- Study period: 2023-2025
-- ============================================================

USE road_analysis;

-- SOURCE REFERENCES
--
-- sql/phase_f_annual_severity.sql
-- docs/phase_f_interpretation.md
-- docs/phase_f_final_validation.md
-- docs/phase_h_dashboard_blueprint.md
--
-- DESIGN RULES
--
-- 1. Reuse the dynamically calculated Phase F shortlist.
-- 2. Preserve the original candidate identities.
-- 3. Produce one row per candidate and study year.
-- 4. KSI = recorded casualty severity codes 1 and 2.
-- 5. Store KSI share as a decimal fraction.
-- 6. Do not introduce additional screening criteria.
-- 7. Do not modify underlying analytical tables.
--
-- Counts are not exposure-adjusted.


CREATE SQL SECURITY DEFINER VIEW
    vw_pbi_investigation_annual AS

SELECT

    s.candidate_id,

    c.collision_year,

    COUNT(*) AS total_casualties,

    SUM(
        CASE
            WHEN a.casualty_severity IN (1, 2)
            THEN 1 ELSE 0
        END
    ) AS ksi_casualties,

    CAST(
        CAST(
            SUM(
                CASE
                    WHEN a.casualty_severity IN (1, 2)
                    THEN 1 ELSE 0
                END
            ) AS DECIMAL(24, 12)
        )
        / NULLIF(COUNT(*), 0)
        AS DECIMAL(18, 10)
    ) AS ksi_share


FROM collisions AS c


INNER JOIN casualties AS a
    ON c.collision_index = a.collision_index


INNER JOIN vw_pbi_investigation_shortlist AS s
    ON c.road_type = s.road_type
    AND c.speed_limit = s.speed_limit
    AND c.light_conditions = s.light_conditions


WHERE c.collision_year BETWEEN 2023 AND 2025


GROUP BY
    s.candidate_id,
    c.collision_year;


-- ============================================================
-- END OF INVESTIGATION ANNUAL REPORTING VIEW
-- ============================================================
