# torchreq_streaming_project/backend/main.py
from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import logging
from hadoop_connector.hdfs_store import write_embedding_to_hdfs
import requests


app = FastAPI(
    title="Torchreq Streaming Backend",
    description="Receives streamed embedding JSONs and stores them to HDFS or local",
    version="1.0.0"
)

# CORS middleware (keep this for Swagger/Browser testing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define the API Router
router = APIRouter()
logging.basicConfig(level=logging.INFO)

class EmbeddingRequest(BaseModel):
    source_id: str
    raw_text: str
    embedding: list

@router.post("/ingest")
async def ingest(data: EmbeddingRequest):
    try:
        logging.info(f"Received payload: {data}")
        path = write_embedding_to_hdfs(data.dict())
        return {"status": "success", "message": f"Embedding stored at {path}"}
    except Exception as e:
        logging.exception("Error while storing embedding to HDFS:")
        return {"status": "error", "detail": str(e)}

def trigger_airflow_dag(dag_id: str):
    airflow_url = f"http://localhost:8080/api/v1/dags/{dag_id}/dagRuns"
    response = requests.post(
        airflow_url,
        auth=('airflow', 'airflow'),  # Replace with your Airflow credentials
        json={"conf": {"run_id": "torchreq_run"}}
    )
    print(f"Triggered Airflow DAG: {dag_id} | Status: {response.status_code}")

# Register the router
app.include_router(router)

# Health check root
@app.get("/")
async def root():
    return {"message": "Torchreq backend is running"}
