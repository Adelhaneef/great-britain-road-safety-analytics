
-- ============================================================
-- Phase H2.2: Power BI category reference mappings
-- Project: Great Britain Road Safety Analytics
-- Database: road_analysis
-- Study period: 2023-2025
-- ============================================================

USE road_analysis;

-- SOURCE REFERENCES
--
-- docs/source_documents/road_safety_data_guide.xlsx
-- Worksheet: 2024_code_list
-- Worksheet: 2011_to_2024_conversion
--
-- docs/phase_h_dashboard_blueprint.md
-- Section 5: Category definitions and mapping decisions
--
-- docs/phase_g_validation_report.md
--
-- DESIGN RULES
--
-- 1. Preserve original category codes.
-- 2. Include categories observed in the study dataset.
-- 3. Do not modify analytical or staging tables.
-- 4. Maintain one unique mapping per field and code.
-- 5. Preserve the revised H1 road-user classification.
-- 6. Unexpected categories must fail reporting validation.


-- ============================================================
-- STEP 1: CREATE CATEGORY REFERENCE TABLE
-- ============================================================

CREATE TABLE ref_pbi_category (
    category_field VARCHAR(50) NOT NULL,
    category_code INT NOT NULL,
    category_label VARCHAR(200) NOT NULL,
    sort_order SMALLINT NULL,
    road_user_group VARCHAR(100) NULL,

    PRIMARY KEY (
        category_field,
        category_code
    ),

    CONSTRAINT chk_pbi_road_user_group
        CHECK (
            (
                category_field = 'casualty_type'
                AND road_user_group IS NOT NULL
            )
            OR
            (
                category_field <> 'casualty_type'
                AND road_user_group IS NULL
            )
        )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4;


-- ============================================================
-- STEP 2: INSERT VERIFIED CATEGORY MAPPINGS
-- ============================================================

START TRANSACTION;

INSERT INTO ref_pbi_category (
    category_field,
    category_code,
    category_label,
    sort_order,
    road_user_group
)
VALUES

-- Collision severity
-- Official guide rows 61-63

('collision_severity', 1, 'Fatal', 1, NULL),
('collision_severity', 2, 'Serious', 2, NULL),
('collision_severity', 3, 'Slight', 3, NULL),

-- Casualty severity
-- Official guide rows 1712-1714

('casualty_severity', 1, 'Fatal', 1, NULL),
('casualty_severity', 2, 'Serious', 2, NULL),
('casualty_severity', 3, 'Slight', 3, NULL),

-- Day of week
-- Official guide rows 73-79
-- Preserve original Sunday-first codes.
-- Sorting values use Monday-first reporting order.

('day_of_week', 1, 'Sunday', 7, NULL),
('day_of_week', 2, 'Monday', 1, NULL),
('day_of_week', 3, 'Tuesday', 2, NULL),
('day_of_week', 4, 'Wednesday', 3, NULL),
('day_of_week', 5, 'Thursday', 4, NULL),
('day_of_week', 6, 'Friday', 5, NULL),
('day_of_week', 7, 'Saturday', 6, NULL),

-- Road type
-- Official guide rows 1268-1275
-- Unobserved codes 12 and -1 excluded.

('road_type', 1, 'Roundabout', NULL, NULL),
('road_type', 2, 'One way street', NULL, NULL),
('road_type', 3, 'Dual carriageway', NULL, NULL),
('road_type', 6, 'Single carriageway', NULL, NULL),
('road_type', 7, 'Slip road', NULL, NULL),
('road_type', 9, 'Unknown', NULL, NULL),

-- Posted speed limit
-- Official guide rows 1276-1278
-- Exceptional code -1 sorted last.
-- Unobserved code 99 excluded.

('speed_limit', 20, '20 mph', 20, NULL),
('speed_limit', 30, '30 mph', 30, NULL),
('speed_limit', 40, '40 mph', 40, NULL),
('speed_limit', 50, '50 mph', 50, NULL),
('speed_limit', 60, '60 mph', 60, NULL),
('speed_limit', 70, '70 mph', 70, NULL),
('speed_limit', -1, 'Data missing or out of range', 999, NULL),

-- Light conditions
-- Official guide rows 1340-1345

('light_conditions', 1, 'Daylight', NULL, NULL),
('light_conditions', 4, 'Darkness - lights lit', NULL, NULL),
('light_conditions', 5, 'Darkness - lights unlit', NULL, NULL),
('light_conditions', 6, 'Darkness - no lighting', NULL, NULL),
('light_conditions', 7, 'Darkness - lighting unknown', NULL, NULL),
('light_conditions', -1, 'Data missing or out of range', NULL, NULL),

-- Casualty type and revised H1 road-user grouping
-- Official guide rows 1761-1792
-- Conversion worksheet row 54
--
-- Code 23: Electric motorcycle.
-- Code 33: Personal Powered Transporter.
-- Code 90: Other vehicle occupant.
--
-- Preserve original numeric codes.
-- Do not reinterpret all historical code 90 records as PPT.

('casualty_type', -1,
 'Data missing or out of range',
 NULL, 'Other or unknown'),

('casualty_type', 0,
 'Pedestrian',
 NULL, 'Pedestrians'),

('casualty_type', 1,
 'Cyclist',
 NULL, 'Cyclists'),

('casualty_type', 2,
 'Motorcycle 50cc and under rider or passenger',
 NULL, 'Motorcyclists'),

('casualty_type', 3,
 'Motorcycle 125cc and under rider or passenger',
 NULL, 'Motorcyclists'),

('casualty_type', 4,
 'Motorcycle over 125cc and up to 500cc rider or passenger',
 NULL, 'Motorcyclists'),

('casualty_type', 5,
 'Motorcycle over 500cc rider or passenger',
 NULL, 'Motorcyclists'),

('casualty_type', 8,
 'Taxi/Private hire car occupant',
 NULL, 'Taxi / private hire occupants'),

('casualty_type', 9,
 'Car occupant',
 NULL, 'Car occupants'),

('casualty_type', 10,
 'Minibus (8–16 passenger seats) occupant',
 NULL, 'Bus, coach and minibus occupants'),

('casualty_type', 11,
 'Bus or coach occupant (17 or more passenger seats)',
 NULL, 'Bus, coach and minibus occupants'),

('casualty_type', 16,
 'Horse rider',
 NULL, 'Other specified road users'),

('casualty_type', 17,
 'Agricultural vehicle occupant',
 NULL, 'Other specified road users'),

('casualty_type', 18,
 'Tram occupant',
 NULL, 'Other specified road users'),

('casualty_type', 19,
 'Van / Goods vehicle (3.5 tonnes mgw or under) occupant',
 NULL, 'Goods vehicle occupants'),

('casualty_type', 20,
 'Goods vehicle (over 3.5t and under 7.5t) occupant',
 NULL, 'Goods vehicle occupants'),

('casualty_type', 21,
 'Goods vehicle (7.5 tonnes mgw and over) occupant',
 NULL, 'Goods vehicle occupants'),

('casualty_type', 22,
 'Mobility scooter rider',
 NULL, 'Mobility scooter riders'),

('casualty_type', 23,
 'Electric motorcycle rider or passenger',
 NULL, 'Motorcyclists'),

('casualty_type', 33,
 'Personal Powered Transporter rider',
 NULL, 'Personal powered transporters'),

('casualty_type', 90,
 'Other vehicle occupant',
 NULL, 'Other or unknown'),

('casualty_type', 97,
 'Motorcycle - unknown cc rider or passenger',
 NULL, 'Motorcyclists'),

('casualty_type', 98,
 'Goods vehicle (unknown weight) occupant',
 NULL, 'Goods vehicle occupants'),

('casualty_type', 99,
 'Unknown vehicle type (self rep only)',
 NULL, 'Other or unknown');

COMMIT;


-- ============================================================
-- END OF CATEGORY MAPPING IMPLEMENTATION
-- ============================================================
