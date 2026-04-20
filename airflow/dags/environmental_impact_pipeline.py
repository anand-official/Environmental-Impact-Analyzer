from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from analytics.impact import compute_and_store_impact_scores
from db.init_db import initialize_database
from db.load import load_environment_dataframe
from ingestion.fetch_openaq import run_ingestion
from processing.transform import process_raw_snapshot


def fetch_data(**context) -> None:
    raw_snapshot_path = str(run_ingestion())
    context["ti"].xcom_push(key="raw_snapshot_path", value=raw_snapshot_path)


def process_data(**context) -> None:
    raw_snapshot_path = context["ti"].xcom_pull(task_ids="fetch_data", key="raw_snapshot_path")
    dataframe, processed_path = process_raw_snapshot(raw_snapshot_path)
    dataframe.to_json(str(processed_path).replace(".csv", ".json"), orient="records", date_format="iso")
    context["ti"].xcom_push(key="processed_path", value=str(processed_path))


def load_to_db(**context) -> None:
    import pandas as pd

    processed_path = context["ti"].xcom_pull(task_ids="process_data", key="processed_path")
    dataframe = pd.read_csv(processed_path, parse_dates=["timestamp"])
    initialize_database()
    load_environment_dataframe(dataframe)


def compute_impact_score(**context) -> None:
    initialize_database()
    compute_and_store_impact_scores()


default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}


with DAG(
    dag_id="environmental_impact_pipeline",
    description="Fetch, process, store, and score air quality measurements.",
    default_args=default_args,
    start_date=datetime(2026, 4, 20),
    schedule="0 */6 * * *",
    catchup=False,
    tags=["environment", "analytics", "openaq"],
) as dag:
    fetch_data_task = PythonOperator(
        task_id="fetch_data",
        python_callable=fetch_data,
    )

    process_data_task = PythonOperator(
        task_id="process_data",
        python_callable=process_data,
    )

    load_to_db_task = PythonOperator(
        task_id="load_to_db",
        python_callable=load_to_db,
    )

    compute_impact_score_task = PythonOperator(
        task_id="compute_impact_score",
        python_callable=compute_impact_score,
    )

    fetch_data_task >> process_data_task >> load_to_db_task >> compute_impact_score_task

