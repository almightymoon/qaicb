# chat_engine/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# install runtime deps (you already use these in build logs)
RUN pip install --no-cache-dir fastapi==0.115.0 uvicorn[standard]==0.30.1 pydantic==2.8.2 httpx==0.27.0

# your app
COPY main.py /app/main.py

# good defaults
ENV PYTHONUNBUFFERED=1
EXPOSE 8000

# start server (this is the missing bit)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
