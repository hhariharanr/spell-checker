"""Conventional baseline: dictionary lookup + edit distance + word frequency.

This is the classic approach (Norvig, 2007):
  * a word is an error if and only if it is not in the dictionary;
  * candidates are the dictionary words at edit distance 1, or, if there are
    none, at edit distance 2;
  * the most frequent candidate at the smallest distance is always applied.

It looks at one word at a time: no context, no real-word errors, no handling
of names or domain terms, no option to abstain.
"""
from __future__ import annotations

from typing import List, Optional

from .candidates import edits1
from .engine import IntelligentSpellChecker, match_case
from .lexical import osa_distance
from .resources import Resources


class BaselineSpellChecker(object):
    description = "dictionary + edit distance + unigram frequency"

    def __init__(self, resources: Optional[Resources] = None):
        self.res = resources or Resources()

    def _known(self, words):
        return [w for w in words if w in self.res.counts]

    def candidates(self, word: str) -> List[str]:
        e1 = edits1(word)
        found = self._known(e1)
        if not found:
            found = self._known(set(e2 for e in e1 for e2 in edits1(e)))
        found = [w for w in set(found) if w != word]
        return sorted(found, key=lambda w: (osa_distance(word, w), -self.res.count(w)))[:10]

    def check(self, text: str) -> dict:
        tokens = IntelligentSpellChecker.tokenize(text)
        issues = []
        for i, t in enumerate(tokens):
            if t["kind"] != "word":
                continue
            lower = t["text"].lower().replace("’", "'")
            if lower.endswith("'s"):
                lower = lower[:-2]
            if lower in self.res.counts or len(lower) == 1:
                continue
            cands = self.candidates(lower)
            issue = {"id": len(issues), "token_index": i, "start": t["start"], "end": t["end"],
                     "word": t["text"], "typed": lower, "type": "non-word",
                     "status": "corrected" if cands else "retained",
                     "recommended": match_case(t["text"], cands[0]) if cands else None,
                     "recommended_word": cands[0] if cands else None,
                     "candidates": [{"word": w, "edit_distance": osa_distance(lower, w),
                                     "corpus_count": self.res.count(w)} for w in cands]}
            issues.append(issue)
        return {"original": text, "corrected": IntelligentSpellChecker.apply(text, issues),
                "tokens": tokens, "issues": issues, "retained": []}
