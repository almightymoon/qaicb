# Quantum AI TorchReq Pipeline

## Architecture
- `backend/`: FastAPI + HDFS Ingest
- `preprocessing/`: embedding + watcher
- `airflow_dags/`: scheduled DAGs
- `training/`: LoRA, LSTM, filtering

## Workflow
1. UiPath saves JSON to `crawler/`
2. `watcher.py` detects → POSTs to FastAPI
3. FastAPI saves JSON + HDFS
4. Airflow triggers ingest & model training
5. LSTM/LoRA models saved to `/models`

## Project Structure
