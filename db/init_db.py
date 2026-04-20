import time

from sqlalchemy import text

from config import settings
from db.load import create_tables
from db.database import engine
from logging_config import setup_logging


def initialize_database(max_retries: int = 10, retry_seconds: int = 3) -> None:
    setup_logging(settings.log_level)

    last_error: Exception | None = None
    for _ in range(max_retries):
        try:
            with engine.begin() as connection:
                connection.execute(text("SELECT 1"))
            create_tables()
            return
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            time.sleep(retry_seconds)

    raise RuntimeError(f"Database initialization failed after {max_retries} attempts: {last_error}")


if __name__ == "__main__":
    initialize_database()

