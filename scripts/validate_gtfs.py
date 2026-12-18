
from pathlib import Path

from transport_pipeline.ingestion.gtfs_validation import validate_gtfs_schema


def main() -> None:
    gtfs_dir = Path("data/raw/gtfs_static/extracted")

    print("Starting GTFS schema validation...\n")

    schemas = validate_gtfs_schema(gtfs_dir)

    print("GTFS schema validation successful!\n")

    for filename, columns in schemas.items():
        print(f"{filename}:")
        print(f"  Columns validated: {len(columns)}")
        print(f"  Fields: {', '.join(columns)}")
        print()


if __name__ == "__main__":
    main()
