from sqlalchemy import text

from transport_pipeline.storage.pipeline_runs import create_pipeline_run, update_pipeline_run_status
from transport_pipeline.storage.postgres import get_engine


def main():
    pipeline_run_id = create_pipeline_run("test_pipeline_status")
    engine = get_engine()
    stmt = text("""
        select 
            pipeline_run_id, 
            status,
            completed_at
        from raw.pipeline_runs 
        where pipeline_run_id = :pipeline_run_id
    """)

    failed_pipeline_run_id = create_pipeline_run("failed_pipeline_status")

    try:
        update_pipeline_run_status(pipeline_run_id, "RUNNING")
        with engine.connect() as conn:
            result = conn.execute(stmt, {"pipeline_run_id": pipeline_run_id}).fetchone()
            assert result is not None, "Returned 0 rows"
            assert result.status == "RUNNING" and result.completed_at is None, (
                "Status is RUNNING, completed at should be null."
            )

        update_pipeline_run_status(pipeline_run_id, "SUCCESS")
        with engine.connect() as conn:
            result = conn.execute(stmt, {"pipeline_run_id": pipeline_run_id}).fetchone()
            assert result.status == "SUCCESS" and result.completed_at is not None, (
                "Status is SUCCESS, completed at should be populated."
            )

        update_pipeline_run_status(failed_pipeline_run_id, "FAILED")
        with engine.connect() as conn:
            result = conn.execute(stmt, {"pipeline_run_id": failed_pipeline_run_id}).fetchone()
            assert result.status == "FAILED" and result.completed_at is not None, (
                "Status is FAILED, completed at should be populated."
            )
    finally:
        engine.dispose()

    print("Passed all pipeline run status changes!")


if __name__ == "__main__":
    main()
