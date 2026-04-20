import json
import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import requests
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from config import RAW_DATA_DIR, settings


logger = logging.getLogger(__name__)

TARGET_POLLUTANTS = {"pm25", "co", "no2"}


class OpenAQClientError(Exception):
    """Raised when the OpenAQ API cannot be queried successfully."""


def _build_headers() -> dict[str, str]:
    if not settings.openaq_api_key:
        raise OpenAQClientError(
            "OPENAQ_API_KEY is not configured. Add it to your environment before running ingestion."
        )
    return {"X-API-Key": settings.openaq_api_key, "Accept": "application/json"}


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    retry=retry_if_exception_type((requests.RequestException, OpenAQClientError)),
    reraise=True,
)
def _get_json(session: requests.Session, endpoint: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    url = f"{settings.openaq_base_url.rstrip('/')}/{endpoint.lstrip('/')}"
    response = session.get(url, headers=_build_headers(), params=params, timeout=settings.openaq_timeout_seconds)

    if response.status_code == 401:
        raise OpenAQClientError("OpenAQ rejected the API key with HTTP 401.")
    if response.status_code == 429:
        raise OpenAQClientError("OpenAQ rate limit reached with HTTP 429.")

    response.raise_for_status()
    return response.json()


def fetch_parameter_catalog(session: requests.Session) -> list[dict[str, Any]]:
    payload = _get_json(session, "/parameters", params={"limit": 100, "page": 1})
    return payload.get("results", [])


def fetch_locations(session: requests.Session, parameter_ids: list[int]) -> list[dict[str, Any]]:
    params = {
        "limit": settings.openaq_location_limit,
        "page": 1,
        "parameters_id": ",".join(str(parameter_id) for parameter_id in parameter_ids),
    }
    payload = _get_json(session, "/locations", params=params)
    return payload.get("results", [])


def fetch_hourly_history_for_sensor(
    session: requests.Session,
    sensor_id: int,
    datetime_from: datetime,
    datetime_to: datetime,
) -> dict[str, Any]:
    limit = min((settings.openaq_history_days * 24) + 24, 500)
    return _get_json(
        session,
        f"/sensors/{sensor_id}/hours",
        params={
            "datetime_from": datetime_from.isoformat(),
            "datetime_to": datetime_to.isoformat(),
            "limit": limit,
            "page": 1,
        },
    )


def _build_supported_parameter_map(parameter_catalog: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    parameter_map: dict[str, dict[str, Any]] = {}
    for parameter in parameter_catalog:
        name = (parameter.get("name") or "").lower()
        if name in TARGET_POLLUTANTS:
            parameter_map[name] = {
                "id": parameter.get("id"),
                "units": parameter.get("units"),
                "display_name": parameter.get("displayName") or parameter.get("name"),
            }
    return parameter_map


def _is_target_sensor(sensor: dict[str, Any]) -> bool:
    parameter_name = ((sensor.get("parameter") or {}).get("name") or "").lower()
    return parameter_name in TARGET_POLLUTANTS


def save_raw_snapshot(snapshot: dict[str, Any]) -> Path:
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"openaq_snapshot_{snapshot['fetched_at'].replace(':', '-').replace('+00:00', 'Z')}.json"
    target_path = RAW_DATA_DIR / filename
    target_path.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    logger.info("Saved raw OpenAQ snapshot to %s", target_path)
    return target_path


def run_ingestion() -> Path:
    logger.info("Starting OpenAQ ingestion run")
    fetched_at_dt = datetime.now(UTC)
    fetched_at = fetched_at_dt.isoformat()
    history_start = fetched_at_dt - timedelta(days=settings.openaq_history_days)
    snapshot: dict[str, Any] = {
        "fetched_at": fetched_at,
        "source": "OpenAQ v3",
        "status": "success",
        "errors": [],
        "parameter_catalog": [],
        "locations": [],
        "historical_measurements": [],
    }

    try:
        with requests.Session() as session:
            parameter_catalog = fetch_parameter_catalog(session)
            snapshot["parameter_catalog"] = parameter_catalog
            parameter_map = _build_supported_parameter_map(parameter_catalog)

            if not parameter_map:
                raise OpenAQClientError("Could not resolve PM2.5, CO, and NO2 parameter IDs from OpenAQ.")

            parameter_ids = [item["id"] for item in parameter_map.values() if item.get("id")]
            locations = fetch_locations(session, parameter_ids=parameter_ids)
            snapshot["locations"] = locations[: settings.openaq_max_locations]

            for location in snapshot["locations"]:
                location_id = location.get("id")
                city = location.get("locality") or location.get("name")

                if location_id is None:
                    logger.warning("Skipping location without an id: %s", location)
                    continue

                for sensor in location.get("sensors", []):
                    sensor_id = sensor.get("id")
                    if sensor_id is None or not _is_target_sensor(sensor):
                        continue

                    try:
                        history_payload = fetch_hourly_history_for_sensor(
                            session,
                            sensor_id=sensor_id,
                            datetime_from=history_start,
                            datetime_to=fetched_at_dt,
                        )
                        snapshot["historical_measurements"].append(
                            {
                                "location_id": location_id,
                                "location_name": location.get("name"),
                                "city": city,
                                "sensor": {
                                    "id": sensor_id,
                                    "parameter": sensor.get("parameter", {}),
                                },
                                "payload": history_payload,
                            }
                        )
                    except Exception as exc:  # noqa: BLE001
                        logger.warning("Failed to fetch hourly history for sensor %s: %s", sensor_id, exc)
                        snapshot["errors"].append(
                            {
                                "location_id": location_id,
                                "sensor_id": sensor_id,
                                "message": str(exc),
                            }
                        )

    except Exception as exc:  # noqa: BLE001
        logger.exception("OpenAQ ingestion failed")
        snapshot["status"] = "partial_failure"
        snapshot["errors"].append({"message": str(exc)})

    return save_raw_snapshot(snapshot)


if __name__ == "__main__":
    from logging_config import setup_logging

    setup_logging(settings.log_level)
    path = run_ingestion()
    logger.info("Ingestion complete: %s", path)
