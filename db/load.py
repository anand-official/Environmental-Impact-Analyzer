import logging

import pandas as pd
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from db.database import Base, SessionLocal, engine
from db.models import EnvironmentData, ImpactScore


logger = logging.getLogger(__name__)


def create_tables() -> None:
    Base.metadata.create_all(bind=engine)
    logger.info("Ensured PostgreSQL tables exist")


def load_environment_dataframe(dataframe: pd.DataFrame) -> int:
    if dataframe.empty:
        logger.warning("No environment rows to load into PostgreSQL")
        return 0

    records = dataframe.to_dict(orient="records")
    with SessionLocal() as session:
        before_count = session.query(EnvironmentData).count()
        statement = insert(EnvironmentData).values(records)
        statement = statement.on_conflict_do_nothing(constraint="uq_environment_data")
        result = session.execute(statement)
        session.commit()
        after_count = session.query(EnvironmentData).count()

    inserted = max(after_count - before_count, 0)
    logger.info("Loaded %s environment records into PostgreSQL", inserted)
    return inserted


def load_impact_scores_dataframe(dataframe: pd.DataFrame) -> int:
    if dataframe.empty:
        logger.warning("No impact score rows to load into PostgreSQL")
        return 0

    records = dataframe.to_dict(orient="records")
    with SessionLocal() as session:
        session.execute(insert(ImpactScore).values(records))
        session.commit()

    inserted = len(records)
    logger.info("Loaded %s impact score records into PostgreSQL", inserted)
    return inserted


def fetch_latest_environment_snapshot() -> pd.DataFrame:
    query = text(
        """
        SELECT city, pollutant, value, timestamp
        FROM (
            SELECT
                city,
                pollutant,
                value,
                timestamp,
                ROW_NUMBER() OVER (
                    PARTITION BY city, pollutant
                    ORDER BY timestamp DESC, id DESC
                ) AS row_number
            FROM environment_data
        ) ranked
        WHERE row_number = 1
        """
    )
    with engine.begin() as connection:
        return pd.read_sql_query(query, connection)


def fetch_city_measurements(session: Session, city: str, days: int = 14) -> pd.DataFrame:
    query = text(
        """
        SELECT city, pollutant, value, timestamp
        FROM environment_data
        WHERE city = :city
          AND timestamp >= NOW() - (:days || ' days')::interval
        ORDER BY timestamp ASC, pollutant ASC
        """
    )
    return pd.read_sql_query(query, session.connection(), params={"city": city, "days": days})


def fetch_latest_scores(session: Session) -> pd.DataFrame:
    query = text(
        """
        SELECT city, score, risk_level, calculated_at
        FROM (
            SELECT
                city,
                score,
                risk_level,
                calculated_at,
                ROW_NUMBER() OVER (
                    PARTITION BY city
                    ORDER BY calculated_at DESC, id DESC
                ) AS row_number
            FROM impact_scores
        ) ranked
        WHERE row_number = 1
        ORDER BY score DESC, city ASC
        """
    )
    return pd.read_sql_query(query, session.connection())
