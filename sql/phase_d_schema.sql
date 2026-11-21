
USE road_analysis;

-- =========================================================
-- PHASE D: DATABASE SCHEMA
-- STATS19 GB Road Safety Analysis, 2023-2025
-- =========================================================

-- 1. STAGING: COLLISIONS
-- CSV values are preserved as text.
-- QA flags are retained here for audit purposes.

CREATE TABLE stg_collisions (
    collision_index VARCHAR(50),
    collision_year VARCHAR(10),
    collision_ref_no VARCHAR(50),
    location_easting_osgr VARCHAR(30),
    location_northing_osgr VARCHAR(30),
    longitude VARCHAR(30),
    latitude VARCHAR(30),
    police_force VARCHAR(10),
    collision_severity VARCHAR(10),
    number_of_vehicles VARCHAR(10),
    number_of_casualties VARCHAR(10),
    date VARCHAR(20),
    day_of_week VARCHAR(10),
    time VARCHAR(10),
    local_authority_district VARCHAR(20),
    local_authority_ons_district VARCHAR(20),
    local_authority_highway VARCHAR(20),
    local_authority_highway_current VARCHAR(20),
    first_road_class VARCHAR(10),
    first_road_number VARCHAR(20),
    road_type VARCHAR(10),
    speed_limit VARCHAR(10),
    junction_detail_historic VARCHAR(10),
    junction_detail VARCHAR(10),
    junction_control VARCHAR(10),
    second_road_class VARCHAR(10),
    second_road_number VARCHAR(20),
    pedestrian_crossing_human_control_historic VARCHAR(10),
    pedestrian_crossing_physical_facilities_historic VARCHAR(10),
    pedestrian_crossing VARCHAR(10),
    light_conditions VARCHAR(10),
    weather_conditions VARCHAR(10),
    road_surface_conditions VARCHAR(10),
    special_conditions_at_site VARCHAR(10),
    carriageway_hazards_historic VARCHAR(10),
    carriageway_hazards VARCHAR(10),
    urban_or_rural_area VARCHAR(10),
    did_police_officer_attend_scene_of_accident VARCHAR(10),
    trunk_road_flag VARCHAR(10),
    lsoa_of_accident_location VARCHAR(20),
    enhanced_severity_collision VARCHAR(10),
    collision_injury_based VARCHAR(10),
    collision_adjusted_severity_serious VARCHAR(30),
    collision_adjusted_severity_slight VARCHAR(30),
    source_year VARCHAR(10),
    source_file VARCHAR(100),
    source_row_number VARCHAR(20),
    date_field_found VARCHAR(10),
    date_parse_failed VARCHAR(10),
    date_year_mismatch VARCHAR(10),
    coordinate_fields_found VARCHAR(10),
    coordinates_complete VARCHAR(10),
    coordinates_numeric VARCHAR(10),
    coordinates_within_approximate_gb_bounds VARCHAR(10),

    INDEX idx_stg_collision_key (collision_index),
    INDEX idx_stg_collision_lineage (source_year, source_file)
) ENGINE=InnoDB;


-- 2. STAGING: CASUALTIES

CREATE TABLE stg_casualties (
    collision_index VARCHAR(50),
    collision_year VARCHAR(10),
    collision_ref_no VARCHAR(50),
    vehicle_reference VARCHAR(10),
    casualty_reference VARCHAR(10),
    casualty_class VARCHAR(10),
    sex_of_casualty VARCHAR(10),
    age_of_casualty VARCHAR(10),
    age_band_of_casualty VARCHAR(10),
    casualty_severity VARCHAR(10),
    pedestrian_location VARCHAR(10),
    pedestrian_movement VARCHAR(10),
    car_passenger VARCHAR(10),
    bus_or_coach_passenger VARCHAR(10),
    pedestrian_road_maintenance_worker VARCHAR(10),
    casualty_type VARCHAR(10),
    casualty_imd_decile VARCHAR(10),
    lsoa_of_casualty VARCHAR(20),
    enhanced_casualty_severity VARCHAR(10),
    casualty_injury_based VARCHAR(10),
    casualty_adjusted_severity_serious VARCHAR(30),
    casualty_adjusted_severity_slight VARCHAR(30),
    casualty_distance_banding VARCHAR(10),
    escooter_flag VARCHAR(10),
    source_year VARCHAR(10),
    source_file VARCHAR(100),
    source_row_number VARCHAR(20),
    date_field_found VARCHAR(10),
    date_parse_failed VARCHAR(10),
    date_year_mismatch VARCHAR(10),

    INDEX idx_stg_casualty_key (collision_index),
    INDEX idx_stg_casualty_lineage (source_year, source_file)
) ENGINE=InnoDB;


-- 3. ANALYTICAL: COLLISIONS

CREATE TABLE collisions (
    collision_index VARCHAR(13) NOT NULL,
    collision_year SMALLINT NOT NULL,
    collision_ref_no VARCHAR(9),

    location_easting_osgr DECIMAL(12,2),
    location_northing_osgr DECIMAL(12,2),
    longitude DECIMAL(10,7),
    latitude DECIMAL(10,7),

    police_force SMALLINT,
    collision_severity SMALLINT,
    number_of_vehicles SMALLINT,
    number_of_casualties SMALLINT,

    date DATE,
    day_of_week TINYINT,
    time TIME,

    local_authority_district INT,
    local_authority_ons_district VARCHAR(9),
    local_authority_highway VARCHAR(9),
    local_authority_highway_current VARCHAR(9),

    first_road_class SMALLINT,
    first_road_number SMALLINT,
    road_type SMALLINT,
    speed_limit SMALLINT,

    junction_detail_historic SMALLINT,
    junction_detail SMALLINT,
    junction_control SMALLINT,
    second_road_class SMALLINT,
    second_road_number SMALLINT,

    pedestrian_crossing_human_control_historic SMALLINT,
    pedestrian_crossing_physical_facilities_historic SMALLINT,
    pedestrian_crossing SMALLINT,

    light_conditions SMALLINT,
    weather_conditions SMALLINT,
    road_surface_conditions SMALLINT,
    special_conditions_at_site SMALLINT,

    carriageway_hazards_historic SMALLINT,
    carriageway_hazards SMALLINT,
    urban_or_rural_area SMALLINT,
    did_police_officer_attend_scene_of_accident SMALLINT,
    trunk_road_flag SMALLINT,

    lsoa_of_accident_location VARCHAR(9),
    enhanced_severity_collision SMALLINT,
    collision_injury_based TINYINT,

    collision_adjusted_severity_serious DOUBLE,
    collision_adjusted_severity_slight DOUBLE,

    source_year SMALLINT NOT NULL,
    source_file VARCHAR(100) NOT NULL,
    source_row_number INT NOT NULL,

    PRIMARY KEY (collision_index),
    UNIQUE KEY uq_collision_lineage
        (source_year, source_file, source_row_number),

    INDEX idx_collision_date (date),
    INDEX idx_collision_severity (collision_severity),
    INDEX idx_collision_ons_district (local_authority_ons_district),
    INDEX idx_collision_year (collision_year)
) ENGINE=InnoDB;


-- 4. ANALYTICAL: CASUALTIES

CREATE TABLE casualties (
    collision_index VARCHAR(13) NOT NULL,
    collision_year SMALLINT NOT NULL,
    collision_ref_no VARCHAR(9),

    vehicle_reference SMALLINT UNSIGNED NOT NULL,
    casualty_reference SMALLINT UNSIGNED NOT NULL,

    casualty_class SMALLINT,
    sex_of_casualty SMALLINT,
    age_of_casualty SMALLINT,
    age_band_of_casualty SMALLINT,
    casualty_severity SMALLINT,

    pedestrian_location SMALLINT,
    pedestrian_movement SMALLINT,
    car_passenger SMALLINT,
    bus_or_coach_passenger SMALLINT,
    pedestrian_road_maintenance_worker SMALLINT,

    casualty_type SMALLINT,
    casualty_imd_decile SMALLINT,
    lsoa_of_casualty VARCHAR(9),

    enhanced_casualty_severity SMALLINT,
    casualty_injury_based TINYINT,

    casualty_adjusted_severity_serious DOUBLE,
    casualty_adjusted_severity_slight DOUBLE,

    casualty_distance_banding SMALLINT,
    escooter_flag TINYINT,

    source_year SMALLINT NOT NULL,
    source_file VARCHAR(100) NOT NULL,
    source_row_number INT NOT NULL,

    PRIMARY KEY (collision_index, casualty_reference),

    UNIQUE KEY uq_casualty_lineage
        (source_year, source_file, source_row_number),

    INDEX idx_casualty_severity (casualty_severity),
    INDEX idx_casualty_type (casualty_type),
    INDEX idx_casualty_age (age_of_casualty),
    INDEX idx_casualty_year (collision_year),

    CONSTRAINT fk_casualty_collision
        FOREIGN KEY (collision_index)
        REFERENCES collisions (collision_index)
        ON UPDATE RESTRICT
        ON DELETE RESTRICT
) ENGINE=InnoDB;
