
from zipfile import ZipFile

from transport_pipeline.ingestion.gtfs_static import (
    download_gtfs_feed,
    extract_gtfs_feed,
)


def main() -> None:
    print("Starting GTFS static feed download...")

    zip_path = download_gtfs_feed()

    print(f"\nDownload successful: {zip_path}")
    print(f"File size: {zip_path.stat().st_size:,} bytes")

    with ZipFile(zip_path, "r") as archive:
        files = archive.namelist()

    print(f"\nFiles found in archive: {len(files)}")

    for filename in files:
        print(f" - {filename}")

    print("\nExtracting GTFS archive...")

    extracted_dir = extract_gtfs_feed(zip_path)

    print(f"\nExtraction successful: {extracted_dir}")

    for file_path in sorted(extracted_dir.iterdir()):
        if file_path.is_file():
            print(f" - {file_path.name} ({file_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
