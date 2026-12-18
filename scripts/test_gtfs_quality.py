
from pathlib import Path

from transport_pipeline.ingestion.gtfs_quality import validate_gtfs_quality


def main() -> None:
    gtfs_dir = Path("data/raw/gtfs_static/extracted")

    print("Starting GTFS data quality validation...\n")

    results = validate_gtfs_quality(gtfs_dir)

    print("\nGTFS data quality validation successful!")
    print("\nValidation results:")

    for dataset, count in results.items():
        print(f"{dataset}: {count:,}")


if __name__ == "__main__":
    main()
