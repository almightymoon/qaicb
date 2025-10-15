#nsfw_onlyfans_bot/tools/validate_personas.py

from pathlib import Path
import json, sys

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "message_templates"

REQUIRED = ["name", "style", "system_prompt"]
OPTIONAL  = ["id", "greeting", "boundaries", "triggers", "signoff"]

def main():
    ok = True
    for f in sorted(TEMPLATES.glob("*.json")):
        try:
            j = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:
            ok = False
            print(f"[ERROR] {f.name}: invalid JSON -> {e}")
            continue
        missing = [k for k in REQUIRED if not j.get(k)]
        if missing:
            ok = False
            print(f"[FAIL ] {f.name}: missing {missing}")
        else:
            pid = j.get("id") or f.stem
            print(f"[ OK  ] {f.name} -> id={pid}, style={j.get('style')}, has_greeting={'greeting' in j}")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
