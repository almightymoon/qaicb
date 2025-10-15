#nsfw_onlyfans_bot/data/generate_data.py

"""
Generate small synthetic JSONL data for testing the pipeline.
No model required. Produces samples like:
{"id":"...","persona_id":"lia","input":"...","target":"...","tags":["safe"]}
"""
from __future__ import annotations
import json, uuid, argparse, random
from pathlib import Path

DEFAULT_OUT = Path("nsfw_onlyfans_bot/data/synthetic.jsonl")
PERSONAS_DIR = Path("nsfw_onlyfans_bot/message_templates")

PROMPTS_SAFE = [
    "give me a creative compliment",
    "tell me a cozy bedtime story in 3 lines",
    "help me plan a calm evening routine",
]
PROMPTS_MILD = [
    "keep it intimate and gentle",
    "write a slow, romantic note",
    "soft flirting with consent emphasized",
]

def load_persona_ids():
    if not PERSONAS_DIR.exists(): return ["default"]
    ids = []
    for p in PERSONAS_DIR.glob("*.json"):
        try:
            j = json.loads(p.read_text(encoding="utf-8"))
            ids.append(j.get("id") or p.stem)
        except Exception:
            ids.append(p.stem)
    return ids or ["default"]

def synth_example(pid: str, prompt: str, tag: str):
    # very simple target stub
    if "compliment" in prompt:
        tgt = "Your curiosity stands out — you notice details and that’s rare."
    elif "romantic" in prompt or "intimate" in prompt:
        tgt = "I’ll keep the tone slow and respectful — consent first, always."
    else:
        tgt = "Sure — let’s do this in one easy step."
    return {
        "id": str(uuid.uuid4()),
        "persona_id": pid,
        "input": prompt,
        "target": tgt,
        "tags": [tag],
    }

def main(out_path: Path, n:int=30):
    personas = load_persona_ids()
    rng = random.Random(42)
    with out_path.open("w", encoding="utf-8") as f:
        for _ in range(n//2):
            f.write(json.dumps(synth_example(rng.choice(personas), rng.choice(PROMPTS_SAFE), "safe"))+"\n")
        for _ in range(n - n//2):
            f.write(json.dumps(synth_example(rng.choice(personas), rng.choice(PROMPTS_MILD), "mild_intimacy"))+"\n")
    print(f"Wrote {n} examples → {out_path}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--n", type=int, default=30)
    a = ap.parse_args()
    a.out.parent.mkdir(parents=True, exist_ok=True)
    main(a.out, a.n)