from sqlalchemy import text

from transport_pipeline.common.config import get_settings
from transport_pipeline.storage.gtfs_feed_versions import (
    create_feed_version,
    update_feed_version_status,
)
from transport_pipeline.storage.pipeline_runs import create_pipeline_run
from transport_pipeline.storage.postgres import get_engine


def main():
    pipeline_run_id = create_pipeline_run("test_feed_version_status")

    source_url = get_settings().gtfs_static_url
    checksum = "test_checksum"

    feed_version_id = create_feed_version(pipeline_run_id, source_url, checksum)

    failed_feed_version_id = create_feed_version(
        pipeline_run_id, source_url, "failed_test_checksum"
    )

    engine = get_engine()

    stmt = text("""
        SELECT
            feed_version_id,
            status,
            loaded_at
        FROM raw.gtfs_feed_versions
        WHERE feed_version_id = :feed_version_id
    """)

    try:
        # Test 1: Initial DOWNLOADED status
        with engine.connect() as conn:
            result = conn.execute(stmt, {"feed_version_id": feed_version_id}).fetchone()

        assert result is not None, "Feed version record not found"
        assert result.status == "DOWNLOADED", "Initial status should be DOWNLOADED"
        assert result.loaded_at is None, "loaded_at should initially be NULL"

        print("Initial DOWNLOADED status test passed!")

        # Test 2: LOADING status
        update_feed_version_status(feed_version_id, "LOADING")

        with engine.connect() as conn:
            result = conn.execute(stmt, {"feed_version_id": feed_version_id}).fetchone()

        assert result is not None, "Feed version record not found"
        assert result.status == "LOADING", "Status should be LOADING"
        assert result.loaded_at is None, "loaded_at should be NULL while loading"

        print("LOADING status test passed!")

        # Test 3: LOADED status
        update_feed_version_status(feed_version_id, "LOADED")

        with engine.connect() as conn:
            result = conn.execute(stmt, {"feed_version_id": feed_version_id}).fetchone()

        assert result is not None, "Feed version record not found"
        assert result.status == "LOADED", "Status should be LOADED"
        assert result.loaded_at is not None, "loaded_at should be populated"

        print("LOADED status test passed!")

        # Test 4: FAILED status
        update_feed_version_status(failed_feed_version_id, "FAILED")

        with engine.connect() as conn:
            result = conn.execute(stmt, {"feed_version_id": failed_feed_version_id}).fetchone()

        assert result is not None, "Failed feed version record not found"
        assert result.status == "FAILED", "Status should be FAILED"
        assert result.loaded_at is None, "loaded_at should remain NULL"

        print("FAILED status test passed!")

    finally:
        engine.dispose()

    print("\nAll feed-version status tests passed!")


if __name__ == "__main__":
    main()
