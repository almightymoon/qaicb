# chat_engine/layers/layer1_reflex.py
def run(message: str, persona: dict) -> dict:
    # quick checks / fast intents
    m = (message or "").lower()
    if "help" in m or "advice" in m:
        return {"score": 0.7, "text": "What’s the goal? I’ll map the quickest step."}
    return {"score": 0.0, "text": ""}
