# torchreq_streaming_project/airflow-docker/dags/timeseries_forecast_dag.py
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.dummy import DummyOperator
from datetime import datetime, timedelta
import requests
import logging
import json
import os

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=1),
}

def trigger_fastapi_ingest():
    url = "http://host.docker.internal:8084/ingest"
    payload = {
        "source_id": "demo-forecast-trigger",
        "raw_text": "Quantum AI forecasting model update triggered via Airflow DAG",
        "embedding": [0.1, 0.2, 0.3]
    }

    try:
        logging.info(f"POSTing to {url} with payload: {payload}")
        response = requests.post(url, json=payload)
        response.raise_for_status()
        logging.info(f"Success: {response.status_code} | Response: {response.text}")
    except requests.RequestException as e:
        logging.error(f"Failed to POST to {url}: {e}")
        raise

# ✅ Add metadata logging (client wants traceability)
def log_training_metadata():
    os.makedirs("/opt/airflow/logs/metadata", exist_ok=True)
    with open("/opt/airflow/logs/metadata/ingest_run.json", "a") as f:
        f.write(json.dumps({
            "timestamp": datetime.utcnow().isoformat(),
            "source": "airflow_trigger",
            "status": "success",
            "note": "Triggered via Airflow DAG"
        }) + "\n")

with DAG(
    dag_id='timeseries_forecast_dag',
    default_args=default_args,
    description='Triggers /ingest endpoint from FastAPI and logs metadata',
    schedule_interval=None,
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['training', 'fastapi', 'quantum_ai']
) as dag:

    start = DummyOperator(task_id='start')
    trigger_ingest = PythonOperator(
        task_id='trigger_fastapi_ingest',
        python_callable=trigger_fastapi_ingest,
    )
    log_metadata = PythonOperator(
        task_id='log_ingest_metadata',
        python_callable=log_training_metadata,
    )
    end = DummyOperator(task_id='end')

    # Task pipeline
    start >> trigger_ingest >> log_metadata >> end
