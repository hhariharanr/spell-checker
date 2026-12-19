"""Language resources: lexicon with frequencies, bigram counts, protected terms."""
from __future__ import annotations

import json
import math
import os
from typing import Dict, List, Set, Tuple

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

CONTRACTIONS = """i'm i've i'll i'd you're you've you'll you'd he's he'll he'd she's she'll she'd
it's it'll we're we've we'll we'd they're they've they'll they'd that's that'll there's
here's what's who's where's when's why's how's let's isn't aren't wasn't weren't hasn't
haven't hadn't doesn't don't didn't won't wouldn't shan't shouldn't can't cannot couldn't
mustn't mightn't needn't ain't o'clock""".split()


class Resources(object):
    """Loads every static language resource once and answers lookups."""

    def __init__(self, data_dir: str = DATA_DIR):
        self.data_dir = data_dir
        self.counts: Dict[str, int] = {}
        with open(os.path.join(data_dir, "frequency_dictionary_en_82_765.txt"), encoding="utf-8") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) == 2:
                    self.counts[parts[0].lower()] = int(parts[1])
        for c in CONTRACTIONS:
            self.counts.setdefault(c, 300000)
        self.total = float(sum(self.counts.values()))
        self.max_log = math.log10(max(self.counts.values()))

        self.bigrams: Dict[Tuple[str, str], int] = {}
        path = os.path.join(data_dir, "frequency_bigramdictionary_en_243_342.txt")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    parts = line.split()
                    if len(parts) == 3:
                        self.bigrams[(parts[0].lower(), parts[1].lower())] = int(parts[2])

        self.domain_terms: Set[str] = self._read_list("domain_terms.txt")
        self.user_terms: Set[str] = self._read_list("user_dictionary.txt")

        self.confusions: Dict[str, Set[str]] = {}
        with open(os.path.join(data_dir, "confusion_sets.json"), encoding="utf-8") as fh:
            for group in json.load(fh)["sets"]:
                for w in group:
                    self.confusions.setdefault(w, set()).update(x for x in group if x != w)

    def _read_list(self, name: str) -> Set[str]:
        out: Set[str] = set()
        path = os.path.join(self.data_dir, name)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        out.add(line.lower())
        return out

    # ------------------------------------------------------------------ lookups
    def in_lexicon(self, word: str) -> bool:
        return word.lower() in self.counts

    def is_protected_term(self, word: str) -> bool:
        w = word.lower()
        return w in self.domain_terms or w in self.user_terms

    def count(self, word: str) -> int:
        return self.counts.get(word.lower(), 0)

    def frequency_score(self, word: str) -> float:
        """log10(count) scaled to [0, 1]; 1.0 is the most frequent word ('the')."""
        c = self.count(word)
        if c <= 0:
            return 0.0
        return min(1.0, math.log10(c) / self.max_log)

    def add_user_term(self, word: str) -> None:
        w = word.lower().strip()
        if not w or w in self.user_terms:
            return
        self.user_terms.add(w)
        with open(os.path.join(self.data_dir, "user_dictionary.txt"), "a", encoding="utf-8") as fh:
            fh.write(w + "\n")

    def confusion_set(self, word: str) -> List[str]:
        return sorted(self.confusions.get(word.lower(), ()))
