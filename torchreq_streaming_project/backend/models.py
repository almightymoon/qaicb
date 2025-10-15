# torchreq_streaming_project/backend/models.py
from pydantic import BaseModel
from typing import List

class IngestPayload(BaseModel):
    source_id: str
    raw_text: str
    embedding: List[float]
