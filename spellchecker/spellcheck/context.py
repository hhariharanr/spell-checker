"""Contextual evidence: how well does a candidate word fit its sentence?

Two interchangeable scorers are provided.

MLMContextScorer   - a pretrained masked language model (DistilBERT by default).
                     The target word is replaced by [MASK] and the model's
                     log-probability of each candidate at that position is read
                     off.  It uses the context on BOTH sides of the word.
NgramContextScorer - a bigram language model with stupid back-off built from the
                     bundled bigram counts.  It needs no download and is used
                     automatically when the neural model cannot be loaded.

Both return, for each candidate, a natural-log probability.
"""
from __future__ import annotations

import math
import os
from typing import Dict, FrozenSet, Iterable, List, Sequence

from .resources import Resources

DEFAULT_MODEL = os.environ.get("SPELL_MLM_MODEL", "distilbert-base-uncased")


class MLMContextScorer(object):
    name = "masked-language-model"

    def __init__(self, model_name: str = DEFAULT_MODEL, window: int = 60):
        import torch
        from transformers import AutoModelForMaskedLM, AutoTokenizer

        self.torch = torch
        self.model_name = model_name
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForMaskedLM.from_pretrained(model_name)
        self.model.eval()
        self.window = window
        self._piece_cache: Dict[str, List[int]] = {}
        self._cache: Dict[tuple, Dict[str, float]] = {}
        self.description = "%s (masked language model)" % os.path.basename(model_name.rstrip("/"))

    def _pieces(self, word: str) -> List[int]:
        ids = self._piece_cache.get(word)
        if ids is None:
            ids = self.tokenizer.convert_tokens_to_ids(self.tokenizer.tokenize(word)) or \
                [self.tokenizer.unk_token_id]
            self._piece_cache[word] = ids
        return ids

    def score_batch(self, words: Sequence[str], index: int, candidates: Iterable[str],
                    masked_sets: Sequence[FrozenSet[int]]) -> List[Dict[str, float]]:
        """Log-probability of each candidate at ``index``.

        ``words``       the sentence as a list of tokens (words and punctuation)
        ``masked_sets`` one entry per variant of the context; each is a set of
                        OTHER positions that are hidden with a single [MASK]
                        (used for neighbouring misspellings and for the
                        occlusion analysis of the explanation component).

        A candidate made of k word-pieces is scored with k [MASK] tokens and
        the SUM of the log-probabilities of its pieces (an approximation of the
        joint probability of the whole word).
        """
        tok = self.tokenizer
        candidates = list(dict.fromkeys(c.lower() for c in candidates))
        results: List[Dict[str, float]] = [dict() for _ in masked_sets]
        todo = []
        for si, mset in enumerate(masked_sets):
            key = (tuple(words), index, mset)
            cached = self._cache.setdefault(key, {})
            for c in candidates:
                if c in cached:
                    results[si][c] = cached[c]
                else:
                    todo.append((si, c))
        if not todo:
            return results

        lo = max(0, index - self.window)
        hi = min(len(words), index + self.window + 1)
        by_k: Dict[int, List[str]] = {}
        for _, c in todo:
            k = len(self._pieces(c))
            if c not in by_k.setdefault(k, []):
                by_k[k].append(c)

        rows, meta = [], []
        need = sorted(set(si for si, _ in todo))
        for si in need:
            mset = masked_sets[si]
            for k in by_k:
                ids, pos = [tok.cls_token_id], []
                for j in range(lo, hi):
                    if j == index:
                        pos = list(range(len(ids), len(ids) + k))
                        ids.extend([tok.mask_token_id] * k)
                    elif j in mset:
                        ids.append(tok.mask_token_id)
                    else:
                        ids.extend(self._pieces(words[j].lower()))
                ids.append(tok.sep_token_id)
                rows.append(ids)
                meta.append((si, k, pos))

        torch = self.torch
        width = max(len(r) for r in rows)
        input_ids = torch.full((len(rows), width), tok.pad_token_id, dtype=torch.long)
        attention = torch.zeros((len(rows), width), dtype=torch.long)
        for r, ids in enumerate(rows):
            input_ids[r, : len(ids)] = torch.tensor(ids)
            attention[r, : len(ids)] = 1
        with torch.no_grad():
            logits = self.model(input_ids=input_ids, attention_mask=attention).logits
        for r, (si, k, pos) in enumerate(meta):
            logp = torch.log_softmax(logits[r, pos, :], dim=-1)
            key = (tuple(words), index, masked_sets[si])
            for c in by_k[k]:
                pieces = self._pieces(c)
                value = float(sum(logp[i, p] for i, p in enumerate(pieces)))
                self._cache[key][c] = value
                results[si][c] = value
        return results

    def score(self, words, index, candidates, masked=frozenset()) -> Dict[str, float]:
        return self.score_batch(words, index, candidates, [frozenset(masked)])[0]

    def top_predictions(self, words, index, masked=frozenset(), n: int = 5) -> List[dict]:
        """What the model itself expects at this position (single word-pieces)."""
        tok, torch = self.tokenizer, self.torch
        lo = max(0, index - self.window)
        hi = min(len(words), index + self.window + 1)
        ids, pos = [tok.cls_token_id], 0
        for j in range(lo, hi):
            if j == index:
                pos = len(ids)
                ids.append(tok.mask_token_id)
            elif j in masked:
                ids.append(tok.mask_token_id)
            else:
                ids.extend(self._pieces(words[j].lower()))
        ids.append(tok.sep_token_id)
        with torch.no_grad():
            logits = self.model(input_ids=torch.tensor([ids])).logits[0, pos]
        probs = torch.softmax(logits, dim=-1)
        out = []
        for p, i in zip(*torch.topk(probs, n * 3)):
            w = tok.convert_ids_to_tokens(int(i))
            if w.isalpha():
                out.append({"word": w, "probability": round(float(p), 4)})
            if len(out) == n:
                break
        return out


class NgramContextScorer(object):
    """Bigram model: log P(w | previous word) + log P(next word | w)."""

    name = "bigram-language-model"
    description = "bigram language model with stupid back-off (no neural model loaded)"

    def __init__(self, resources: Resources, backoff: float = 0.4):
        self.res = resources
        self.backoff = backoff

    def _cond(self, prev: str, word: str) -> float:
        big = self.res.bigrams.get((prev, word), 0)
        prev_count = self.res.count(prev)
        if big and prev_count:
            return min(1.0, big / float(prev_count))
        return self.backoff * (self.res.count(word) + 1.0) / self.res.total

    def _neighbour(self, words, index, step, masked):
        j = index + step
        while 0 <= j < len(words):
            if j in masked:
                return None
            if any(ch.isalpha() for ch in words[j]):
                return words[j].lower()
            if words[j] in ".!?;:":
                return None
            j += step
        return None

    def score_batch(self, words, index, candidates, masked_sets):
        out = []
        for mset in masked_sets:
            prev = self._neighbour(words, index, -1, mset)
            nxt = self._neighbour(words, index, +1, mset)
            scores = {}
            for c in candidates:
                c = c.lower()
                lp = math.log(self._cond(prev, c)) if prev else \
                    math.log((self.res.count(c) + 1.0) / self.res.total)
                if nxt:
                    lp += math.log(self._cond(c, nxt))
                scores[c] = lp
            out.append(scores)
        return out

    def score(self, words, index, candidates, masked=frozenset()):
        return self.score_batch(words, index, candidates, [frozenset(masked)])[0]

    def top_predictions(self, words, index, masked=frozenset(), n: int = 5):
        return []


def load_context_scorer(resources: Resources, prefer: str = "auto"):
    """Return the neural scorer when it can be loaded, else the bigram scorer."""
    if prefer in ("auto", "mlm") and prefer != "ngram":
        try:
            return MLMContextScorer()
        except Exception as exc:  # no internet, no torch ...
            if prefer == "mlm":
                raise
            print("[spellcheck] masked language model unavailable (%s: %s); "
                  "falling back to the bigram language model."
                  % (type(exc).__name__, str(exc).splitlines()[0][:120]))
    return NgramContextScorer(resources)
