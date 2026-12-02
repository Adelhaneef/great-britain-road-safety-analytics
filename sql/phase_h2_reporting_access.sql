
-- ============================================================
-- Phase H2.7.1: Restricted Power BI reporting access
-- Project: Great Britain Road Safety Analytics
-- Database: road_analysis
-- ============================================================

-- Execute using an authorised setup account.
--
-- The reporting account receives SELECT access only
-- on the five curated reporting views.
--
-- No direct analytical or staging table access.
-- No database-wide privileges.
-- No write privileges.
--
-- MySQL generates the password during account creation.
-- Store the generated password securely outside Git.
--
-- First-time installation only.


USE road_analysis;


-- ============================================================
-- CREATE LOCAL REPORTING ACCOUNT
-- ============================================================

CREATE USER 'road_pbi_reader'@'127.0.0.1'
IDENTIFIED BY RANDOM PASSWORD;


-- ============================================================
-- GRANT VIEW-LEVEL REPORTING ACCESS
-- ============================================================

GRANT SELECT
ON road_analysis.vw_pbi_collisions
TO 'road_pbi_reader'@'127.0.0.1';


GRANT SELECT
ON road_analysis.vw_pbi_casualties
TO 'road_pbi_reader'@'127.0.0.1';


GRANT SELECT
ON road_analysis.vw_pbi_district_recurrence
TO 'road_pbi_reader'@'127.0.0.1';


GRANT SELECT
ON road_analysis.vw_pbi_investigation_shortlist
TO 'road_pbi_reader'@'127.0.0.1';


GRANT SELECT
ON road_analysis.vw_pbi_investigation_annual
TO 'road_pbi_reader'@'127.0.0.1';


-- ============================================================
-- VERIFY ASSIGNED PRIVILEGES
-- ============================================================

SHOW GRANTS FOR 'road_pbi_reader'@'127.0.0.1';


-- ============================================================
-- END OF REPORTING ACCESS SCRIPT
-- ============================================================
