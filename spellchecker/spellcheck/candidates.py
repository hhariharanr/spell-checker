"""Candidate generation.

Three complementary sources are combined:

1. Edit distance  - every lexicon word within 1 or 2 Damerau-Levenshtein edits
                    (insertion, deletion, substitution, transposition).
2. Phonetic match - lexicon words with the same Metaphone key, which recovers
                    "sounds-like" errors that are far away in edit distance
                    (e.g. "nolej" -> "knowledge").
3. Confusion sets - for real words only: homophones / commonly confused words
                    (their/there, affect/effect ...), see data/confusion_sets.json.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Set

from .lexical import osa_distance, phonetic_code
from .resources import Resources

ALPHABET = "abcdefghijklmnopqrstuvwxyz'"


def edits1(word: str) -> Set[str]:
    splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
    deletes = [a + b[1:] for a, b in splits if b]
    transposes = [a + b[1] + b[0] + b[2:] for a, b in splits if len(b) > 1]
    replaces = [a + c + b[1:] for a, b in splits if b for c in ALPHABET]
    inserts = [a + c + b for a, b in splits for c in ALPHABET]
    return set(deletes + transposes + replaces + inserts)


class CandidateGenerator(object):
    def __init__(self, resources: Resources, max_candidates: int = 12,
                 phonetic_max_distance: int = 4):
        self.res = resources
        self.max_candidates = max_candidates
        self.phonetic_max_distance = phonetic_max_distance
        self.phonetic_index: Dict[str, List[str]] = defaultdict(list)
        for w in resources.counts:
            if len(w) > 1 and w.isalpha():
                self.phonetic_index[phonetic_code(w)].append(w)
        self._cache: Dict[str, List[dict]] = {}

    def _known(self, words) -> Set[str]:
        return set(w for w in words if w in self.res.counts and len(w) > 1 or w in ("a", "i"))

    def for_nonword(self, word: str) -> List[dict]:
        """Candidates for a word that is not in the lexicon."""
        word = word.lower()
        if word in self._cache:
            return self._cache[word]
        found: Dict[str, Set[str]] = defaultdict(set)
        e1 = edits1(word)
        for w in self._known(e1):
            found[w].add("edit distance 1")
        # distance 2 is only searched for words of 4+ letters: for very short
        # words almost every other short word is two edits away.
        if len(word) >= 4:
            for e in e1:
                for w in self._known(edits1(e)):
                    if w not in found:
                        found[w].add("edit distance 2")
        code = phonetic_code(word)
        if code and len(word) >= 3:
            for w in self.phonetic_index.get(code, ()):
                if osa_distance(word, w) <= self.phonetic_max_distance:
                    found[w].add("same pronunciation key")
        found.pop(word, None)
        out = [{"word": w, "sources": sorted(src), "distance": osa_distance(word, w)}
               for w, src in found.items()]
        # keep the lexically closest / most frequent ones for the (costly) context step
        out.sort(key=lambda c: (c["distance"], -self.res.count(c["word"])))
        out = out[: self.max_candidates]
        self._cache[word] = out
        return out

    def for_realword(self, word: str, min_count: int) -> List[dict]:
        """Alternatives for a valid word that may be wrong in its context."""
        word = word.lower()
        found: Dict[str, Set[str]] = defaultdict(set)
        for w in self.res.confusion_set(word):
            if w in self.res.counts:
                found[w].add("confusion set")
        if len(word) >= 3:
            for w in self._known(edits1(word)):
                if (len(w) >= 3 and self.res.count(w) >= min_count
                        and not _inflection_pair(word, w)):
                    found[w].add("edit distance 1")
        found.pop(word, None)
        out = [{"word": w, "sources": sorted(src), "distance": osa_distance(word, w)}
               for w, src in found.items()]
        out.sort(key=lambda c: (0 if "confusion set" in c["sources"] else 1,
                                -self.res.count(c["word"])))
        return out[: self.max_candidates]


def _inflection_pair(a: str, b: str) -> bool:
    """True for pairs such as walk/walks or play/played.

    Those are grammatical (agreement / tense) alternations rather than spelling
    errors, and proposing them would produce many false alarms.
    """
    short, long_ = (a, b) if len(a) <= len(b) else (b, a)
    for suffix in ("s", "es", "d", "ed", "'s"):
        if long_ == short + suffix:
            return True
    return False
