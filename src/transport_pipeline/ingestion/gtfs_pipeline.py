from transport_pipeline.common.config import get_settings
from transport_pipeline.ingestion.gtfs_static import (
    calculate_file_checksum,
    download_gtfs_feed,
    extract_gtfs_feed,
)
from transport_pipeline.ingestion.gtfs_validation import validate_gtfs_schema
from transport_pipeline.storage.gtfs_feed_versions import (
    create_feed_version,
    update_feed_version_status,
)
from transport_pipeline.storage.pipeline_runs import (
    create_pipeline_run,
    update_pipeline_run_status,
)


def run_gtfs_ingestion():
    pipeline_run_id = create_pipeline_run("gtfs_static_ingestion")
    feed_version_id = None

    try:
        zip_file = download_gtfs_feed()

        checksum = calculate_file_checksum(zip_file)

        source_url = get_settings().gtfs_static_url

        feed_version_id = create_feed_version(
            pipeline_run_id,
            source_url,
            checksum,
        )
        print(f"Feed version {feed_version_id}")

        update_feed_version_status(feed_version_id, "LOADING")

        extracted_feed = extract_gtfs_feed(zip_file)

        files = validate_gtfs_schema(extracted_feed)

        update_feed_version_status(feed_version_id, "DOWNLOADED")
        update_pipeline_run_status(pipeline_run_id, "SUCCESS")

        print(f"Number of files: {len(files)}")
        for file in files:
            print(f"Validated: {file}")

    except Exception:
        update_pipeline_run_status(pipeline_run_id, "FAILED")

        if feed_version_id is not None:
            update_feed_version_status(feed_version_id, "FAILED")

        raise


if __name__ == "__main__":
    run_gtfs_ingestion()
