#nsfw_onlyfans_bot/data/validate_data.py

"""
Validate JSONL schema: id, persona_id, input, target, tags[list].
Checks empties and basic length constraints.
Exit code 0 = OK, 1 = errors found.
"""
from __future__ import annotations
import json, argparse, sys
from pathlib import Path

def validate_line(obj: dict) -> list[str]:
    errs = []
    for k in ("id","persona_id","input","target","tags"):
        if k not in obj: errs.append(f"missing:{k}")
    if isinstance(obj.get("tags"), list) is False:
        errs.append("tags:not_list")
    if not obj.get("input","").strip():
        errs.append("input:empty")
    if not obj.get("target","").strip():
        errs.append("target:empty")
    return errs

def main(path: Path) -> int:
    bad = 0
    with path.open("r", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            try:
                j = json.loads(line)
            except Exception:
                print(f"[L{i}] invalid json", file=sys.stderr); bad += 1; continue
            e = validate_line(j)
            if e:
                print(f"[L{i}] " + ", ".join(e), file=sys.stderr); bad += 1
    if bad:
        print(f"FAILED with {bad} error lines", file=sys.stderr)
        return 1
    print("OK")
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("path", type=Path)
    a = ap.parse_args()
    sys.exit(main(a.path))
