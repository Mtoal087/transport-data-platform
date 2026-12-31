from uuid import uuid4

from sqlalchemy import text

from transport_pipeline.storage.postgres import get_engine


def create_pipeline_run(pipeline_name: str) -> str:
    uid = uuid4()
    params = {"pipeline_run_id": uid, "pipeline_name": pipeline_name}
    engine = get_engine()
    stmt = text("""
        insert into raw.pipeline_runs (
            pipeline_run_id,
            pipeline_name
        ) values (
            :pipeline_run_id,
            :pipeline_name
        )
    """)
    with engine.begin() as conn:
        conn.execute(stmt, params)
    engine.dispose()
    return str(uid)


def update_pipeline_run_status(
    pipeline_run_id: str,
    status: str,
) -> None:
    engine = get_engine()
    params = {
        "pipeline_run_id": pipeline_run_id,
        "status": status,
    }
    stmt = text("""
        update raw.pipeline_runs
        set status = cast(:status as varchar(30)),
            completed_at = case 
                when cast(:status as varchar(30)) in ('SUCCESS','FAILED') 
                then NOW() 
            end
        where pipeline_run_id = :pipeline_run_id
    """)
    try:
        with engine.begin() as conn:
            conn.execute(stmt, params)
    finally:
        engine.dispose()
