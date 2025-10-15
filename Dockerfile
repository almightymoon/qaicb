# ---- API image only (no TorchServe here) ----
FROM python:3.11-slim AS builder
WORKDIR /app

# system deps for build + curl for healthcheck in final image
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential git curl && rm -rf /var/lib/apt/lists/*

COPY requirements-api.txt /app/
RUN python -m pip install --upgrade pip
RUN pip wheel -r requirements-api.txt -w /wheels

FROM python:3.11-slim AS api
WORKDIR /app

# curl needed for HEALTHCHECK
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

# non-root user
RUN groupadd -r app && useradd -r -g app app
ENV PATH="/home/app/.local/bin:${PATH}"

# install deps from wheels
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/*

# app code
COPY . /app
RUN chown -R app:app /app
USER app

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -fsS http://localhost:8000/health || exit 1

CMD ["uvicorn", "nsfw_onlyfans_bot.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
