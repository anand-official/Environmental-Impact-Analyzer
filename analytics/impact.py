import logging
from datetime import UTC, datetime

import pandas as pd

from db.load import fetch_latest_environment_snapshot, load_impact_scores_dataframe


logger = logging.getLogger(__name__)


def calculate_impact_score(pm25: float, co: float, no2: float) -> float:
    return (0.4 * pm25) + (0.3 * co) + (0.3 * no2)


def classify_risk(score: float) -> str:
    if score < 50:
        return "Low"
    if score < 100:
        return "Moderate"
    return "High"


def compute_impact_scores_frame(environment_frame: pd.DataFrame) -> pd.DataFrame:
    if environment_frame.empty:
        logger.warning("Environment frame is empty; no impact scores computed")
        return pd.DataFrame(columns=["city", "score", "risk_level", "calculated_at"])

    pivot = (
        environment_frame.pivot_table(
            index="city",
            columns="pollutant",
            values="value",
            aggfunc="last",
            fill_value=0.0,
        )
        .reset_index()
        .rename_axis(None, axis=1)
    )

    for pollutant in ("PM2.5", "CO", "NO2"):
        if pollutant not in pivot.columns:
            pivot[pollutant] = 0.0

    pivot["score"] = pivot.apply(
        lambda row: calculate_impact_score(
            pm25=float(row["PM2.5"]),
            co=float(row["CO"]),
            no2=float(row["NO2"]),
        ),
        axis=1,
    )
    pivot["risk_level"] = pivot["score"].apply(classify_risk)
    pivot["calculated_at"] = datetime.now(UTC)
    result = pivot[["city", "score", "risk_level", "calculated_at"]].sort_values(by="score", ascending=False)
    logger.info("Computed impact scores for %s cities", len(result))
    return result


def compute_and_store_impact_scores() -> pd.DataFrame:
    latest_environment_frame = fetch_latest_environment_snapshot()
    scores_frame = compute_impact_scores_frame(latest_environment_frame)
    load_impact_scores_dataframe(scores_frame)
    return scores_frame
