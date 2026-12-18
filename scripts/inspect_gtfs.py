
from pathlib import Path

import pandas as pd

GTFS_DIR = Path("data/raw/gtfs_static/extracted")

GTFS_FILES = [
    "agency.txt",
    "routes.txt",
    "stops.txt",
    "trips.txt",
    "stop_times.txt",
    "calendar.txt",
    "calendar_dates.txt",
    "shapes.txt",
]


def inspect_gtfs_file(filename: str) -> None:
    file_path = GTFS_DIR / filename

    print(f"\n{'=' * 60}")
    print(f"FILE: {filename}")
    print("=" * 60)

    # Read only five rows to avoid loading large files into memory.
    df = pd.read_csv(file_path, nrows=5)

    print(f"\nColumns ({len(df.columns)}):")

    for column in df.columns:
        print(f" - {column}")

    print("\nSample records:")
    print(df.to_string(index=False))


def main() -> None:
    for filename in GTFS_FILES:
        inspect_gtfs_file(filename)


if __name__ == "__main__":
    main()
