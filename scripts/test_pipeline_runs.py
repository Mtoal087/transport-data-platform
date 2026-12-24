from uuid import UUID

from sqlalchemy import text

from transport_pipeline.storage.pipeline_runs import create_pipeline_run
from transport_pipeline.storage.postgres import get_engine


def main():
    uid = create_pipeline_run("gtfs_static_ingestion")
    try:
        UUID(uid)
        print("Valid uuid")
    except ValueError as err:
        raise AssertionError(f"Not a valid UUID: {uid}") from err

    stmt = text("""
        select 
            pipeline_run_id, 
            pipeline_name, 
            status 
        from raw.pipeline_runs 
        where pipeline_run_id = :pipeline_run_id
    """)
    engine = get_engine()
    with engine.begin() as conn:
        result = conn.execute(stmt, {"pipeline_run_id": uid})
        row = result.fetchone()
        assert row is not None, "Returned 0 rows"
        assert row.pipeline_name.lower() == 'gtfs_static_ingestion', """
            Pipeline name does not equal 'gtfs_static_ingestion'
        """
        print("Pipeline name test passed!")
        assert row.status.lower() == 'running', "Status is not running"
        print("Status = running!")

    engine.dispose()

if __name__ == '__main__':
    main()