# chat_engine/layers/layer3_strategic.py
def run(message: str, persona: dict, l1: dict, l2: dict) -> dict:
    # choose best candidate
    pick = l1 if (l1.get("score",0) >= l2.get("score",0)) else l2
    return {"text": pick.get("text","")}
