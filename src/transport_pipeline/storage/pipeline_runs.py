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