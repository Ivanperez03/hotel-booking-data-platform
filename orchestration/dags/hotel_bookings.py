from datetime import datetime, timedelta
from pathlib import Path

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PROJECT = str(Path(__file__).resolve().parents[2])

with DAG(
    dag_id="hotel_bookings",
    schedule="@daily",
    start_date=datetime(2015, 7, 1),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
):
    ingestion = BashOperator(
        task_id="load_bookings",
        # Runs at midnight, so it loads the day that has just ended
        bash_command="uv run python ingestion/load_bookings.py {{ macros.ds_add(ds, -1) }}",
        cwd=PROJECT,
    )
    transform = BashOperator(
        task_id="transform",
        bash_command="uv run dbt build",
        cwd=f"{PROJECT}/transform",
    )
    predict = BashOperator(
        task_id="predict",
        bash_command="uv run python ml/predict.py",
        cwd=PROJECT,
    )

    ingestion >> transform >> predict
