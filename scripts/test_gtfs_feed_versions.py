from pathlib import Path
from uuid import UUID

from sqlalchemy import text

from transport_pipeline.common.config import get_settings
from transport_pipeline.ingestion.gtfs_static import calculate_file_checksum
from transport_pipeline.storage.gtfs_feed_versions import create_feed_version
from transport_pipeline.storage.pipeline_runs import create_pipeline_run
from transport_pipeline.storage.postgres import get_engine


def main():
    zip_files = list(Path("data/raw/gtfs_static").glob("*.zip"))
    if not zip_files:
        raise FileNotFoundError("No GTFS ZIP files found")
    gtfs_zip = zip_files[0]
    checksum = calculate_file_checksum(gtfs_zip)

    pipeline_run_id = create_pipeline_run("gtfs_static_ingestion")
    source_url = get_settings().gtfs_static_url
    feed_version_id = create_feed_version(pipeline_run_id, source_url, checksum)

    assert isinstance(feed_version_id, int), "Feed version ID must be an integer"

    stmt = text("""
        SELECT
            feed_version_id,
            pipeline_run_id,
            source_url,
            file_checksum,
            status
        FROM raw.gtfs_feed_versions
        WHERE feed_version_id = :feed_version_id;
    """)

    engine = get_engine()
    try:
        with engine.begin() as conn:
            result = conn.execute(stmt, {"feed_version_id": feed_version_id})
            row = result.fetchone()
            assert row is not None, "Feed version record was not found"
            assert row.feed_version_id == feed_version_id, "Feed version ID is incorrect"
            assert row.pipeline_run_id == UUID(pipeline_run_id), "Pipeline run ID is incorrect"
            assert row.file_checksum == checksum, "File checksum is incorrect"
            assert row.status == "DOWNLOADED", "Status is incorrect"
            assert row.source_url == source_url, "Source URL is incorrect"
            
            print("Feed version database tests passed!")
    finally:
        engine.dispose()

if __name__ == '__main__':
    main()