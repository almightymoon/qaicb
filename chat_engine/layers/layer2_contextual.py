# chat_engine/layers/layer2_contextual.py
def run(message: str, persona: dict, history: list) -> dict:
    # shallow context echo
    hint = ""
    for t in reversed(history or []):
        if t.get("role") == "user":
            hint = t.get("text","")[:60]
            break
    txt = f"{message}"
    if hint:
        txt = f"{message} (earlier you asked: “{hint}”)"
    return {"score": 0.6 if hint else 0.3, "text": txt}
