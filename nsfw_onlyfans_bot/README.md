# NSFW OnlyFans Bot (Service)

FastAPI service that:
- classifies text (NSFW / illegal / minor / mild intimacy),
- runs a 3-layer reply pipeline (reflex → contextual → strategic),
- routes safe chats to **ChatEngine** (general core) and intimate/NSFW chats to the **NSFW core**,
- stores short session memory,
- exposes health and Prometheus metrics.

## Quick start

### 1 Install

python -m venv .venv && source .venv/bin/activate     # Windows: .\.venv\Scripts\activate
pip install -r requirements.txt



2 Env (same shell you will run the bot)

export CHAT_ENGINE_URL="http://127.0.0.1:9000"
export NSFW_ENGINE_URL="http://127.0.0.1:9000"
export API_KEY="supersecret123"


Windows PowerShell:

$env:CHAT_ENGINE_URL="http://127.0.0.1:9000"
$env:NSFW_ENGINE_URL="http://127.0.0.1:9000"
$env:API_KEY="supersecret123"



3) Run
uvicorn nsfw_onlyfans_bot.main:app --reload --port 8000



Docs: http://127.0.0.1:8001/docs

Metrics: http://127.0.0.1:8001/metrics

If API_KEY is set, send header X-API-Key: supersecret123.

Endpoints

GET /health → { ok, personas, sensitive_words_loaded }

GET /personas → list of loaded personas

POST /classify → { text, strict? } → classification JSON

POST /chat → { message, persona_id?, user_id?, session_id?, debug? }

POST /session/reset → { user_id?, session_id?, all? }

GET /metrics → Prometheus metrics



Examples

Health

curl -H "X-API-Key: supersecret123" http://127.0.0.1:8001/health


Classify

curl -X POST http://127.0.0.1:8001/classify \
  -H "Content-Type: application/json" -H "X-API-Key: supersecret123" \
  -d '{"text":"give me a creative compliment"}'


Chat (safe → general core)

curl -X POST http://127.0.0.1:8001/chat \
  -H "Content-Type: application/json" -H "X-API-Key: supersecret123" \
  -d '{"message":"give me a creative compliment","persona_id":"lia","user_id":"u1","session_id":"s1"}'


Chat (soft intimacy → NSFW core)

curl -X POST http://127.0.0.1:8001/chat \
  -H "Content-Type: application/json" -H "X-API-Key: supersecret123" \
  -d '{"message":"keep it intimate and gentle","persona_id":"nyla","user_id":"u1","session_id":"s1"}'


Reset session

curl -X POST http://127.0.0.1:8001/session/reset \
  -H "Content-Type: application/json" -H "X-API-Key: supersecret123" \
  -d '{"user_id":"u1","session_id":"s1"}'



Routing summary

Illegal/minor → blocked.

Safe → /generate on ChatEngine.

NSFW or mild intimacy (and persona supports/defaults NSFW) → /generate_nsfw.

If ChatEngine is down → falls back to local pipeline/stub.