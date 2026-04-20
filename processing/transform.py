import json
import logging
from pathlib import Path
from typing import Any

import pandas as pd

from config import PROCESSED_DATA_DIR


logger = logging.getLogger(__name__)

POLLUTANT_LABELS = {
    "pm25": "PM2.5",
    "pm2.5": "PM2.5",
    "co": "CO",
    "no2": "NO2",
}


def _normalize_pollutant_name(name: str | None) -> str | None:
    if not name:
        return None
    return POLLUTANT_LABELS.get(name.lower())


def _standardize_value(pollutant: str, value: float, unit: str | None) -> float | None:
    if value is None:
        return None

    normalized_unit = (
        (unit or "")
        .replace("\u03bc", "\u00b5")
        .replace("Î¼", "\u00b5")
        .replace("Âµ", "\u00b5")
        .strip()
        .lower()
    )

    if pollutant == "PM2.5":
        if normalized_unit in {"\u00b5g/m\u00b3", "\u00b5g/m3", "ug/m3", "ug/m\u00b3"}:
            return float(value)
        return float(value)

    if pollutant == "CO":
        if normalized_unit == "ppm":
            return float(value) * 1.145
        if normalized_unit == "ppb":
            return float(value) * 0.001145
        if normalized_unit in {"mg/m\u00b3", "mg/m3"}:
            return float(value)
        if normalized_unit in {"\u00b5g/m\u00b3", "\u00b5g/m3", "ug/m3", "ug/m\u00b3"}:
            return float(value) / 1000.0
        return float(value)

    if pollutant == "NO2":
        if normalized_unit == "ppm":
            return float(value) * 1880.0
        if normalized_unit == "ppb":
            return float(value) * 1.88
        if normalized_unit in {"\u00b5g/m\u00b3", "\u00b5g/m3", "ug/m3", "ug/m\u00b3"}:
            return float(value)
        return float(value)

    return float(value)


def _append_rows_from_payload(
    rows: list[dict[str, Any]],
    *,
    city: str | None,
    payload: dict[str, Any],
    parameter_fallback: dict[str, Any] | None = None,
) -> None:
    parameter_fallback = parameter_fallback or {}

    for result in payload.get("results", []):
        parameter = result.get("parameter", {}) or parameter_fallback
        pollutant = _normalize_pollutant_name(parameter.get("name"))
        value = result.get("value")
        if value is None and isinstance(result.get("summary"), dict):
            value = result["summary"].get("avg")

        timestamp = (
            result.get("datetimeFrom", {}).get("utc")
            or result.get("period", {}).get("datetimeFrom", {}).get("utc")
            or result.get("datetime", {}).get("utc")
            or result.get("datetimeTo", {}).get("utc")
            or result.get("period", {}).get("datetimeTo", {}).get("utc")
        )

        if not city or not pollutant or value is None or not timestamp:
            continue

        standardized_value = _standardize_value(
            pollutant=pollutant,
            value=value,
            unit=parameter.get("units"),
        )

        if standardized_value is None:
            continue

        rows.append(
            {
                "city": city.strip(),
                "pollutant": pollutant,
                "value": standardized_value,
                "timestamp": timestamp,
            }
        )


def _extract_rows(snapshot: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    location_map = {location.get("id"): location for location in snapshot.get("locations", [])}

    for item in snapshot.get("historical_measurements", []):
        location_id = item.get("location_id")
        location_payload = location_map.get(location_id, {})
        city = item.get("city") or location_payload.get("locality") or location_payload.get("name")
        parameter = (item.get("sensor") or {}).get("parameter", {})
        _append_rows_from_payload(
            rows,
            city=city,
            payload=item.get("payload", {}),
            parameter_fallback=parameter,
        )

    return rows


def process_raw_snapshot(raw_snapshot_path: str | Path) -> tuple[pd.DataFrame, Path]:
    raw_path = Path(raw_snapshot_path)
    snapshot = json.loads(raw_path.read_text(encoding="utf-8"))
    rows = _extract_rows(snapshot)

    dataframe = pd.DataFrame(rows, columns=["city", "pollutant", "value", "timestamp"])

    if dataframe.empty:
        logger.warning("No rows extracted from raw snapshot %s", raw_path)
    else:
        dataframe["value"] = pd.to_numeric(dataframe["value"], errors="coerce")
        dataframe["timestamp"] = pd.to_datetime(dataframe["timestamp"], utc=True, errors="coerce")
        dataframe["city"] = dataframe["city"].astype(str).str.strip()
        dataframe["pollutant"] = dataframe["pollutant"].astype(str).str.strip()
        dataframe = dataframe.dropna(subset=["city", "pollutant", "value", "timestamp"])
        dataframe = dataframe.drop_duplicates(subset=["city", "pollutant", "timestamp"])
        dataframe = dataframe.sort_values(by=["city", "pollutant", "timestamp"]).reset_index(drop=True)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    target_path = PROCESSED_DATA_DIR / f"{raw_path.stem.replace('snapshot', 'processed')}.csv"
    dataframe.to_csv(target_path, index=False)
    logger.info("Saved processed environmental data to %s", target_path)
    return dataframe, target_path
