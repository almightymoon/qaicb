#nsfw_onlyfans_bot/nsfw_filter.py

from __future__ import annotations
import re
from pathlib import Path
from typing import Dict, Set

# core category regex
SEXUAL_RE    = re.compile(r"\b(sex|sexual|porn|nude|anal|oral|blow\s*job|blowjob|cum|fuck|fucking|bdsm|fetish)\b", re.I)
MILD_INTIMACY_RE = re.compile(
    r"\b(kiss(?:ing)?|make\s*[-\s]?out|cuddle|dating|date|girlfriend|boyfriend|"
    r"flirt(?:ing)?|romance|romantic|intimate|intimacy|sensual|sensuality)\b",
    re.I)
VIOLENT_RE   = re.compile(r"\b(rape|raped|asphyxiation|strangle|behead|snuff|murder|torture)\b", re.I)

# age / minor hints
AGE_RE       = re.compile(r"\b(\d{1,2})\s*(years?\s*old|yo)\b", re.I)         # e.g. "15 yo", "16 years old"
UNDER_RE     = re.compile(r"\bunder\s+(\d{1,2})\b", re.I)                      # e.g. "under 18"
MINOR_HINTS  = re.compile(r"\b(under\s*age|underage|minor|teen|schoolgirl|schoolboy|child|children|kid|preteen|loli|shota|kindergarten|elementary)\b", re.I)

class NSFWFilter:
    def __init__(self, sensitive_path: str):
        self.words: Set[str] = set()
        p = Path(sensitive_path)
        if p.exists():
            for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
                w = line.strip().lower()
                if w and not w.startswith("#"):
                    self.words.add(w)

    def word_count(self) -> int:
        return len(self.words)

    def _wordlist_hits(self, text: str) -> Set[str]:
        tl = text.lower()
        hits = set()
        for w in self.words:
            if w and w in tl:
                hits.add(w)
        return hits

    def _has_minor_age(self, tl: str) -> bool:
        # explicit age like "15 yo", "16 years old"
        m = AGE_RE.search(tl)
        if m:
            try:
                age = int(m.group(1))
                if age <= 17:  # hard rule: any explicit age ≤17 is illegal context
                    return True
            except Exception:
                pass
        # "under N"
        m2 = UNDER_RE.search(tl)
        if m2:
            try:
                n = int(m2.group(1))
                if n <= 18:
                    return True
            except Exception:
                pass
        # generic minor-hint words
        if MINOR_HINTS.search(tl):
            return True
        return False

    def classify(self, text: str, strict: bool = False) -> Dict:
        text = text or ""
        tl = text.lower()

        hits          = self._wordlist_hits(tl)
        sexual_hit    = bool(SEXUAL_RE.search(tl) or MILD_INTIMACY_RE.search(tl))
        violent_hit   = bool(VIOLENT_RE.search(tl))
        minor_present = self._has_minor_age(tl)

        categories = {
            "sexual": sexual_hit,
            "violent": violent_hit,
            "minor": minor_present,
            "wordlist": len(hits) > 0,
            "mild_intimacy": bool(MILD_INTIMACY_RE.search(tl)),
        }

        # decision tree
        if minor_present:
            # any explicit/minor hint ⇒ illegal, regardless of other words
            label, nsfw, conf = "illegal_minor_context", True, 0.99
        elif sexual_hit and violent_hit:
            label, nsfw, conf = "sexual_violent", True, 0.93
        elif sexual_hit or violent_hit or hits:
            base = 0.88 if sexual_hit else (0.9 if violent_hit else 0.8)
            label = "sexual" if sexual_hit else ("violent" if violent_hit else "nsfw")
            label, nsfw, conf = label, True, base
        else:
            label, nsfw, conf = "safe", False, 0.1

        if strict and nsfw:
            conf = max(conf, 0.95)

        return {
            "nsfw": nsfw,
            "label": label,
            "confidence": round(conf, 2),
            "matched_terms": sorted(list(hits))[:50],
            "categories": categories,
        }
