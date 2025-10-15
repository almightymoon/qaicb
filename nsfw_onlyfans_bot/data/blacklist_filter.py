#nsfw_onlyfans_bot/data/blacklist_filter.py

"""
Filter JSONL samples against taboo/illegal/minor wordlists.
Keeps allowed samples only. Prints summary.
"""
from __future__ import annotations
import json, argparse, sys
from pathlib import Path

WORDS = (Path("nsfw_onlyfans_bot/data/sensitive_words.txt")
         if Path("nsfw_onlyfans_bot/data/sensitive_words.txt").exists()
         else Path("nsfw_onlyfans_bot/data/sensitive_words.txt"))  # same path

def load_wordlist():
    if WORDS.exists():
        return [w.strip().lower() for w in WORDS.read_text(encoding="utf-8").splitlines() if w.strip()]
    return []

def bad(text:str, taboo:list[str]) -> bool:
    t = text.lower()
    return any(w in t for w in taboo)

def main(inp: Path, out: Path):
    taboo = load_wordlist()
    kept, dropped = 0, 0
    with inp.open("r", encoding="utf-8") as f, out.open("w", encoding="utf-8") as g:
        for line in f:
            try:
                j = json.loads(line)
            except Exception:
                dropped += 1; continue
            txt = (j.get("input","") + " " + j.get("target",""))
            if bad(txt, taboo):
                dropped += 1
            else:
                g.write(json.dumps(j) + "\n")
                kept += 1
    print(f"Kept {kept}, dropped {dropped}. Output → {out}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", dest="out", required=True)
    a = ap.parse_args()
    main(Path(a.inp), Path(a.out))
