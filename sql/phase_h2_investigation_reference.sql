-- Phase H2.6: Investigation interpretation reference
-- Generated from docs/phase_h2_investigation_interpretations.csv
-- Source SHA-256: 9d093ee2c3d93e36673c7bd5e49c526cae29b669856f285765074cf3609107ac
-- Original interpretation evidence: docs/phase_f_finding_cards/
-- Candidate identities validated against Phase F.

USE road_analysis;

CREATE TABLE ref_pbi_investigation (
    candidate_id VARCHAR(4) NOT NULL,
    road_type INT NOT NULL,
    speed_limit INT NOT NULL,
    light_conditions INT NOT NULL,

    evidence_summary TEXT NOT NULL,
    investigation_hypothesis TEXT NOT NULL,
    follow_up_evidence TEXT NOT NULL,
    data_quality_notes TEXT NOT NULL,

    PRIMARY KEY (candidate_id),

    UNIQUE KEY uq_pbi_investigation_configuration (
        road_type,
        speed_limit,
        light_conditions
    )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;

START TRANSACTION;

INSERT INTO ref_pbi_investigation (
    candidate_id,
    road_type,
    speed_limit,
    light_conditions,
    evidence_summary,
    investigation_hypothesis,
    follow_up_evidence,
    data_quality_notes
) VALUES
('F-01', 6, 30, 1, 'Largest recorded KSI burden among the shortlisted configurations: 22,070 casualties. Between 2023 and 2025, total casualties fell while KSI increased by 91 and KSI share rose by 2.12 percentage points.', 'Road-network prevalence, traffic exposure, road-user composition and geographic differences may contribute to the recorded pattern.', 'Traffic volumes, vehicle-distance exposure, geographic concentrations, road-user distributions, junction layouts and longer-term records.', '3 missing coordinate pairs; 0 nonmissing coordinates outside approximate bounds; 16 Heathrow-coded collisions; 352 distinct recorded district codes. Not exposure-adjusted.'),
('F-02', 6, 60, 1, 'Second-largest recorded KSI burden: 10,671 casualties. KSI share increased from 28.76% in 2023 to 30.00% in 2025, while annual KSI counts remained relatively similar.', 'Traffic exposure, road alignment, junction characteristics, roadside environments and road-user composition may influence the recorded severity distribution.', 'Vehicle-distance exposure, geographic concentrations, road-user breakdowns, road alignment, junction layouts and comparable longer-term records.', '1 missing coordinate pair; 0 nonmissing coordinates outside approximate bounds; 0 Heathrow-coded collisions; 303 distinct recorded district codes. Not exposure-adjusted.'),
('F-03', 6, 30, 4, 'Recorded KSI casualties fell from 3,100 to 2,961 between 2023 and 2025, while KSI share increased from 23.84% to 26.21%.', 'Changes in total casualty volume, road-user composition, after-dark travel activity and lighting infrastructure may help explain the opposing movements.', 'Annual traffic exposure after dark, casualty severity by road-user type, collision locations, lighting infrastructure and reporting comparability.', '3 missing coordinate pairs; 0 nonmissing coordinates outside approximate bounds; 10 Heathrow-coded collisions; 351 distinct recorded district codes. Not exposure-adjusted.'),
('F-04', 6, 20, 1, 'Recorded KSI casualties increased from 1,816 to 2,548 between 2023 and 2025, the largest absolute increase among shortlisted candidates. KSI share rose by 3.33 percentage points.', 'Changes in 20 mph road-network coverage, road classification, travel exposure and reporting may contribute to the observed increase.', 'Road-network coverage by year, dates of speed-limit changes, walking and cycling exposure, local road-user mix and site-level records.', '1 missing coordinate pair; 0 nonmissing coordinates outside approximate bounds; 5 Heathrow-coded collisions; 341 distinct recorded district codes. Not exposure-adjusted.'),
('F-05', 6, 60, 6, 'Recorded KSI share reached 33.41% in 2025, the highest among the ten shortlisted configurations that year. Three-year KSI burden was 3,934 casualties.', 'Rurality, road geometry, roadside conditions, night-time journey patterns and vehicle composition may contribute to the recorded severity distribution.', 'Traffic exposure by time and vehicle class, lighting infrastructure, alignment, junctions, roadside conditions and casualty composition.', '0 missing coordinate pairs; 0 nonmissing coordinates outside approximate bounds; 0 Heathrow-coded collisions; 293 distinct recorded district codes. Not exposure-adjusted.'),
('F-06', 6, 40, 1, 'Total recorded casualties fell from 5,360 to 5,198 between 2023 and 2025, while KSI increased from 1,212 to 1,262 and KSI share rose to 24.28%.', 'Differences in urban context, junction density, road design, traffic exposure and road-user composition may influence the severity distribution.', 'Traffic exposure, road-environment classifications, road-user severity breakdowns, junction characteristics and longer-term collision records.', '2 missing coordinate pairs; 0 nonmissing coordinates outside approximate bounds; 0 Heathrow-coded collisions; 347 distinct recorded district codes. Not exposure-adjusted.'),
('F-07', 3, 70, 1, 'Recorded KSI casualties increased from 877 to 945 between 2023 and 2025 while total casualties declined. KSI share increased from 17.19% to 18.92%.', 'Vehicle mileage, freight activity, journey patterns, road geometry and vehicle composition may contribute to the observed pattern.', 'Vehicle-mile exposure, traffic volumes, junction layouts, vehicle-type distributions and comparable longer-term records.', '1 missing coordinate pair; 0 nonmissing coordinates outside approximate bounds; 0 Heathrow-coded collisions; 300 distinct recorded district codes. Not exposure-adjusted.'),
('F-08', 6, 20, 4, 'Recorded casualties increased from 3,835 to 4,357 between 2023 and 2025. KSI increased from 766 to 978. The 2025 KSI share exceeded 2023 but was below 2024.', 'Expansion or reclassification of 20 mph roads, changes in after-dark journeys, road-user composition and local conditions may influence recorded counts.', 'Dates and locations of 20 mph designation changes, after-dark traffic and pedestrian exposure, street lighting, crossings and junction information.', '0 missing coordinate pairs; 0 nonmissing coordinates outside approximate bounds; 1 Heathrow-coded collision; 300 distinct recorded district codes. Not exposure-adjusted.'),
('F-09', 6, 50, 1, 'Recorded KSI casualties increased from 757 to 812 between 2023 and 2025 despite similar total casualty volumes. KSI share rose from 25.76% to 27.40%.', 'Road geometry, built-environment differences, travel exposure and reporting variation may contribute to the severity distribution.', 'Traffic exposure, local road characteristics, casualty and vehicle-type distributions, junction information and longer-term records.', '0 missing coordinate pairs; 0 nonmissing coordinates outside approximate bounds; 0 Heathrow-coded collisions; 299 distinct recorded district codes. Not exposure-adjusted.'),
('F-10', 3, 30, 1, 'Recorded KSI casualties fell from 644 to 626 between 2023 and 2025 while KSI share increased from 17.39% to 18.75%.', 'Urban road design, junction arrangements, changing exposure, road-user composition and reporting variation may influence the recorded pattern.', 'Road and junction classifications, traffic exposure, road-user distributions, geographic concentrations and longer-term reporting records.', '0 missing coordinate pairs; 0 nonmissing coordinates outside approximate bounds; 2 Heathrow-coded collisions; 314 distinct recorded district codes. Not exposure-adjusted.');

COMMIT;
