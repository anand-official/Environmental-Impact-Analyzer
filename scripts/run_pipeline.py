import logging

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from analytics.impact import compute_and_store_impact_scores
from config import settings
from db.load import create_tables, load_environment_dataframe
from ingestion.fetch_openaq import run_ingestion
from logging_config import setup_logging
from processing.transform import process_raw_snapshot


logger = logging.getLogger(__name__)


def main() -> None:
    setup_logging(settings.log_level)
    create_tables()

    raw_snapshot_path = run_ingestion()
    dataframe, processed_path = process_raw_snapshot(raw_snapshot_path)
    inserted_rows = load_environment_dataframe(dataframe)
    impact_scores_frame = compute_and_store_impact_scores()

    logger.info("Pipeline finished")
    logger.info("Processed file: %s", processed_path)
    logger.info("Inserted environment rows: %s", inserted_rows)
    logger.info("Computed impact score rows: %s", len(impact_scores_frame))


if __name__ == "__main__":
    main()
