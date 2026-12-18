
from sqlalchemy import URL, create_engine, text
from sqlalchemy.engine import Engine

from transport_pipeline.common.config import get_settings


def get_engine() -> Engine:
    settings = get_settings()

    database_url = URL.create(
        drivername="postgresql+psycopg",
        username=settings.postgres_user,
        password=settings.postgres_password,
        host=settings.postgres_host,
        port=settings.postgres_port,
        database=settings.postgres_db,
    )

    return create_engine(
        database_url,
        pool_pre_ping=True,
        echo=False,
    )


def test_connection() -> None:
    engine = get_engine()

    with engine.connect() as connection:
        result = connection.execute(
            text(
                """
                SELECT
                    current_database(),
                    current_user,
                    NOW();
                """
            )
        )

        pipeline_count = connection.execute(
            text("SELECT COUNT(*) FROM raw.pipeline_runs")
        ).scalar_one()

        print(f"Pipeline runs currently recorded: {pipeline_count}")

        database, user, timestamp = result.fetchone()

        print(f"Connected to database: {database}")
        print(f"Connected as user: {user}")
        print(f"Database timestamp: {timestamp}")

    engine.dispose()
