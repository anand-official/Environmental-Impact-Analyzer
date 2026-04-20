from datetime import UTC, datetime

import pandas as pd
from sqlalchemy import text
from sqlalchemy.orm import Session

from analytics.anomaly import add_anomaly_flags


def get_cities(session: Session) -> list[str]:
    query = text("SELECT DISTINCT city FROM environment_data ORDER BY city ASC")
    dataframe = pd.read_sql_query(query, session.connection())
    return dataframe["city"].dropna().tolist()


def get_latest_city_snapshot(session: Session, city: str) -> pd.DataFrame:
    query = text(
        """
        SELECT pollutant, value, timestamp
        FROM (
            SELECT
                pollutant,
                value,
                timestamp,
                ROW_NUMBER() OVER (
                    PARTITION BY pollutant
                    ORDER BY timestamp DESC, id DESC
                ) AS row_number
            FROM environment_data
            WHERE city = :city
        ) ranked
        WHERE row_number = 1
        ORDER BY pollutant ASC
        """
    )
    return pd.read_sql_query(query, session.connection(), params={"city": city})


def get_latest_impact(session: Session, city: str) -> dict:
    query = text(
        """
        SELECT city, score, risk_level, calculated_at
        FROM impact_scores
        WHERE city = :city
        ORDER BY calculated_at DESC, id DESC
        LIMIT 1
        """
    )
    dataframe = pd.read_sql_query(query, session.connection(), params={"city": city})
    if dataframe.empty:
        raise LookupError(f"No impact score found for city '{city}'.")

    record = dataframe.iloc[0].to_dict()
    snapshot = get_latest_city_snapshot(session, city)
    breakdown = []
    current_pollution_level = 0.0

    for row in snapshot.to_dict(orient="records"):
        current_pollution_level += float(row["value"])
        breakdown.append(
            {
                "pollutant": row["pollutant"],
                "value": float(row["value"]),
                "timestamp": pd.to_datetime(row["timestamp"], utc=True).to_pydatetime(),
            }
        )

    return {
        "city": record["city"],
        "score": round(float(record["score"]), 2),
        "risk_level": record["risk_level"],
        "current_pollution_level": round(current_pollution_level, 2),
        "calculated_at": pd.to_datetime(record["calculated_at"], utc=True).to_pydatetime(),
        "pollutant_breakdown": breakdown,
    }


def get_top_polluted(session: Session, limit: int = 10) -> list[dict]:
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
        LIMIT :limit
        """
    )
    dataframe = pd.read_sql_query(query, session.connection(), params={"limit": limit})
    if dataframe.empty:
        return []

    return [
        {
            "city": row["city"],
            "score": round(float(row["score"]), 2),
            "risk_level": row["risk_level"],
            "calculated_at": pd.to_datetime(row["calculated_at"], utc=True).to_pydatetime(),
        }
        for row in dataframe.to_dict(orient="records")
    ]


def get_city_trend(session: Session, city: str, days: int = 14) -> list[dict]:
    query = text(
        """
        SELECT city, pollutant, value, timestamp
        FROM environment_data
        WHERE city = :city
          AND timestamp >= :from_timestamp
        ORDER BY timestamp ASC, pollutant ASC
        """
    )
    from_timestamp = datetime.now(UTC) - pd.Timedelta(days=days)
    dataframe = pd.read_sql_query(
        query,
        session.connection(),
        params={"city": city, "from_timestamp": from_timestamp},
    )
    dataframe = add_anomaly_flags(dataframe)

    if dataframe.empty:
        return []

    return [
        {
            "pollutant": row["pollutant"],
            "value": round(float(row["value"]), 2),
            "timestamp": pd.to_datetime(row["timestamp"], utc=True).to_pydatetime(),
            "is_anomaly": bool(row["is_anomaly"]),
        }
        for row in dataframe.to_dict(orient="records")
    ]
