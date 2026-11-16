from pathlib import Path
import csv
import openpyxl

project_root = Path.cwd()
workbook_path = (
    project_root
    / "docs"
    / "source_documents"
    / "road_safety_data_guide.xlsx"
)

output_dir = project_root / "outputs" / "phase_c"
output_dir.mkdir(parents=True, exist_ok=True)

target_fields = {
    "collision_index",
    "collision_year",
    "collision_ref_no",
    "latitude",
    "longitude",
    "location_easting_osgr",
    "location_northing_osgr",
    "collision_severity",
    "number_of_vehicles",
    "number_of_casualties",
    "date",
    "day_of_week",
    "time",
    "speed_limit",
    "junction_detail",
    "junction_detail_historic",
    "junction_control",
    "pedestrian_crossing",
    "pedestrian_crossing_human_control_historic",
    "pedestrian_crossing_physical_facilities_historic",
    "weather_conditions",
    "road_surface_conditions",
    "carriageway_hazards",
    "carriageway_hazards_historic",
    "urban_or_rural_area",
    "police_force",
    "local_authority_district",
    "casualty_class",
    "sex_of_casualty",
    "age_of_casualty",
    "age_band_of_casualty",
    "casualty_severity",
    "casualty_type",
    "casualty_distance_banding",
    "casualty_reference",
    "vehicle_reference",
    "enhanced_casualty_severity",
    "casualty_injury_based",
    "casualty_adjusted_severity_serious",
    "casualty_adjusted_severity_slight",
    "enhanced_severity_collision",
    "collision_injury_based",
    "collision_adjusted_severity_serious",
    "collision_adjusted_severity_slight",
    "escooter_flag",
}

workbook = openpyxl.load_workbook(
    workbook_path,
    read_only=True,
    data_only=True
)

output_path = output_dir / "official_guide_relevant_rows.csv"

with output_path.open("w", newline="", encoding="utf-8-sig") as output_file:
    writer = csv.writer(output_file)

    writer.writerow([
        "worksheet",
        "excel_row",
        "table",
        "field_name",
        "code_or_format",
        "label",
        "note",
    ])

    for sheet_name in [
        "2024_code_list",
        "2011_to_2024_conversion",
    ]:
        sheet = workbook[sheet_name]

        for row_number, row in enumerate(
            sheet.iter_rows(min_row=2, values_only=True),
            start=2,
        ):
            values = list(row)

            if sheet_name == "2024_code_list":
                table, field_name, code, label, note = (
                    values + [None] * (5 - len(values))
                )[:5]

                if field_name in target_fields:
                    writer.writerow([
                        sheet_name,
                        row_number,
                        table,
                        field_name,
                        code,
                        label,
                        note,
                    ])

            else:
                (
                    table,
                    old_field,
                    old_code,
                    old_label,
                    new_field,
                    new_code,
                    new_label,
                ) = (values + [None] * (7 - len(values)))[:7]

                if (
                    old_field in target_fields
                    or new_field in target_fields
                ):
                    writer.writerow([
                        sheet_name,
                        row_number,
                        table,
                        f"{old_field} -> {new_field}",
                        f"{old_code} -> {new_code}",
                        f"{old_label} -> {new_label}",
                        None,
                    ])

workbook.close()

print("Guide inspection complete.")
print(f"Source workbook: {workbook_path}")
print(f"Extracted rows: {output_path}")
print(f"Target fields requested: {len(target_fields)}")
print("Source workbook was opened read-only.")
