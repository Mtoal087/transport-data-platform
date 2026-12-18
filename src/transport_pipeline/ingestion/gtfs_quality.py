
from pathlib import Path

import pandas as pd


def validate_gtfs_quality(gtfs_dir: Path) -> dict[str, int]:
    """
    Validate GTFS records and relationships between tables.

    Returns:
        Dictionary containing dataset counts and validation metrics.
    """
    print("Loading GTFS reference tables...")

    routes = pd.read_csv(
        gtfs_dir / "routes.txt",
        dtype=str,
        keep_default_na=False,
    )

    stops = pd.read_csv(
        gtfs_dir / "stops.txt",
        dtype=str,
        keep_default_na=False,
    )

    trips = pd.read_csv(
        gtfs_dir / "trips.txt",
        dtype=str,
        keep_default_na=False,
    )

    # Check primary keys for duplicates.
    primary_keys = {
        "routes.route_id": routes["route_id"],
        "stops.stop_id": stops["stop_id"],
        "trips.trip_id": trips["trip_id"],
    }

    for name, values in primary_keys.items():
        if values.eq("").any() or values.duplicated().any():
            raise ValueError(f"Invalid or duplicate primary key: {name}")

    # Build reference sets for foreign key validation.
    route_ids = set(routes["route_id"])
    stop_ids = set(stops["stop_id"])
    trip_ids = set(trips["trip_id"])

    # Validate trip-to-route relationships.
    invalid_routes = set(trips["route_id"]) - route_ids

    if invalid_routes:
        raise ValueError(
            f"Trips reference {len(invalid_routes)} missing routes"
        )

    print("Validating stop_times relationships...")

    referenced_trips = set()
    stop_time_rows = 0

    seen_stop_sequences: set[tuple[str, str]] = set()

    # Process stop_times in chunks to limit memory usage.
    for chunk in pd.read_csv(
        gtfs_dir / "stop_times.txt",
        dtype=str,
        keep_default_na=False,
        chunksize=100_000,
    ):
        stop_time_rows += len(chunk)

        referenced_trips.update(chunk["trip_id"])
        # referenced_stops.update(chunk["stop_id"])

        if chunk[["trip_id", "stop_sequence"]].eq("").any().any():
            raise ValueError("stop_times contains empty trip IDs or sequences")

        # Check for duplicate stop sequences across all chunks.
        for key in zip(
            chunk["trip_id"],
            chunk["stop_sequence"],
            strict=True,
        ):
            if key in seen_stop_sequences:
                raise ValueError(
                    f"Duplicate stop sequence within a trip: {key}"
                )

            seen_stop_sequences.add(key)

        # Check trip and stop references.
        invalid_trip_refs = set(chunk["trip_id"]) - trip_ids
        invalid_stop_refs = set(chunk["stop_id"]) - stop_ids

        if invalid_trip_refs:
            raise ValueError(
                f"stop_times references {len(invalid_trip_refs)} missing trips"
            )

        if invalid_stop_refs:
            raise ValueError(
                f"stop_times references {len(invalid_stop_refs)} missing stops"
            )

    # Every trip should have at least one stop time.
    trips_without_stops = trip_ids - referenced_trips

    if trips_without_stops:
        raise ValueError(
            f"{len(trips_without_stops)} trips have no stop_times records"
        )

    # Validate geographic coordinates.
    latitude = pd.to_numeric(stops["stop_lat"], errors="coerce")
    longitude = pd.to_numeric(stops["stop_lon"], errors="coerce")

    invalid_coordinates = (
        latitude.isna()
        | longitude.isna()
        | ~latitude.between(-90, 90)
        | ~longitude.between(-180, 180)
    )

    if invalid_coordinates.any():
        raise ValueError(
            f"{invalid_coordinates.sum()} stops have invalid coordinates"
        )

    return {
        "routes": len(routes),
        "stops": len(stops),
        "trips": len(trips),
        "stop_times": stop_time_rows,
        "trips_without_stop_times": len(trips_without_stops),
        "invalid_coordinates": int(invalid_coordinates.sum()),
    }
