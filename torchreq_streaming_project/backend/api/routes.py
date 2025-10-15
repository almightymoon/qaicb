# torchreq_streaming_project/backend/api/routes.py

from fastapi import APIRouter
from fastapi.responses import JSONResponse
import os
import uuid
import json
from hadoop_connector.hdfs_store import save_to_hdfs
from models import IngestPayload  

router = APIRouter()

SAVE_DIR = "saved_json"

# Function to trigger Airflow DAG (make sure this is implemented properly)
def trigger_airflow_dag(dag_id: str):
    # Logic to trigger the Airflow DAG, for example using Airflow's REST API.
    try:
        # Replace with actual logic to trigger the DAG
        print(f"Triggering Airflow DAG: {dag_id}")
        # Example: requests.post("http://localhost:8080/api/experimental/dags/{dag_id}/dag_runs")
    except Exception as e:
        print(f"Error while triggering Airflow DAG: {e}")

@router.post("/ingest")
async def ingest_data(payload: IngestPayload):
    try:
        data = payload.dict()  # Convert Pydantic model to dict

        # Create directory to save locally
        os.makedirs(SAVE_DIR, exist_ok=True)
        file_id = str(uuid.uuid4())
        file_path = os.path.join(SAVE_DIR, f"{file_id}.json")

        # Save locally
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        # Save to HDFS
        save_to_hdfs(data['source_id'], data)

        # Trigger Airflow DAG after data is saved
        trigger_airflow_dag("timeseries_forecast_dag")  # Trigger the Airflow DAG

        # Return success response
        return JSONResponse(content={"status": "success", "file": file_id})

    except Exception as e:
        # Catch errors and return failure response
        print(f"Error: {e}")
        return JSONResponse(content={"status": "error", "detail": str(e)}, status_code=400)
