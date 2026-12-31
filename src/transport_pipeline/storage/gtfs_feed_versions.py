from sqlalchemy import text

from transport_pipeline.storage.postgres import get_engine


def create_feed_version(pipeline_run_id: str, source_url: str, file_checksum: str,) -> int:
    engine = get_engine()
    params = {
        "pipeline_run_id": pipeline_run_id, 
        "source_url": source_url, 
        "file_checksum": file_checksum
    }
    sql = text("""
        insert into raw.gtfs_feed_versions (
            pipeline_run_id, 
            source_url, 
            file_checksum
        ) values (
            :pipeline_run_id,
            :source_url,
            :file_checksum
        )
        returning feed_version_id
    """)
    with engine.begin() as conn:
        result = conn.execute(sql, params)
        feed_version_id = result.scalar_one()
    engine.dispose()
    return int(feed_version_id)

def update_feed_version_status(
    feed_version_id: int,
    status: str,
) -> None:
    engine = get_engine()
    params = {
        "feed_version_id": feed_version_id,
        "status": status
    }
    stmt = text("""
        update raw.gtfs_feed_versions
        set status = cast(:status as varchar(30)),
            loaded_at = case
                when cast(:status as varchar(30)) = 'LOADED'
                then NOW()
            end
        where feed_version_id = :feed_version_id
    """)
    try:
        with engine.begin() as conn:
            conn.execute(stmt, params)
    finally:
        engine.dispose()