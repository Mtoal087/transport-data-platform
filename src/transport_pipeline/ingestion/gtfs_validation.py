
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = {
    "agency.txt": {
        "agency_name",
        "agency_url",
        "agency_timezone",
    },
    "routes.txt": {
        "route_id",
        "route_type",
    },
    "stops.txt": {
        "stop_id",
    },
    "trips.txt": {
        "trip_id",
        "route_id",
        "service_id",
    },
    "stop_times.txt": {
        "trip_id",
        "arrival_time",
        "departure_time",
        "stop_id",
        "stop_sequence",
    },
    "calendar.txt": {
        "service_id",
        "monday",
        "tuesday",
        "wednesday",
        "thursday",
        "friday",
        "saturday",
        "sunday",
        "start_date",
        "end_date",
    },
    "calendar_dates.txt": {
        "service_id",
        "date",
        "exception_type",
    },
    "shapes.txt": {
        "shape_id",
        "shape_pt_lat",
        "shape_pt_lon",
        "shape_pt_sequence",
    },
}


def validate_gtfs_schema(gtfs_dir: Path) -> dict[str, list[str]]:
    """
    Validate required columns in extracted GTFS files.

    Returns:
        Dictionary mapping filenames to their available columns.

    Raises:
        FileNotFoundError: If a required GTFS file is missing.
        ValueError: If required columns are missing.
    """
    schemas = {}
    validation_errors = []

    for filename, required_columns in REQUIRED_COLUMNS.items():
        file_path = gtfs_dir / filename

        if not file_path.is_file():
            raise FileNotFoundError(f"Required GTFS file missing: {file_path}")

        # Read only the header, not the entire dataset.
        columns = set(pd.read_csv(file_path, nrows=0).columns)

        missing_columns = required_columns - columns

        if missing_columns:
            validation_errors.append(
                f"{filename}: missing columns {sorted(missing_columns)}"
            )

        schemas[filename] = sorted(columns)

    # GTFS requires at least one of these route name fields.
    route_columns = set(schemas["routes.txt"])

    if not {"route_short_name", "route_long_name"}.intersection(route_columns):
        validation_errors.append(
            "routes.txt: requires route_short_name or route_long_name"
        )

    if validation_errors:
        raise ValueError(
            "GTFS schema validation failed:\n"
            + "\n".join(validation_errors)
        )

    return schemas
