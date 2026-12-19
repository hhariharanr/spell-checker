"""The proposed spell checker: detection, candidate generation, ranking, decision.

Pipeline for every sentence
---------------------------
1. Tokenise (character offsets are kept so the interface can highlight words).
2. Classify every word: in lexicon / protected term / abbreviation /
   likely proper noun / unknown.
3. NON-WORD stage: for every unknown word generate candidates (edit distance,
   phonetic key), score them and decide.
4. REAL-WORD stage: for every valid word that has confusable alternatives
   (confusion set or one edit away), score the word itself together with its
   alternatives and flag it only when an alternative wins clearly.
5. Ranking.  One formula is used for both stages:

       final = w_lex * lexical + w_phon * phonetic + w_freq * frequency + w_ctx * context

   lexical   1 - DamerauLevenshtein / length of the longer word
   phonetic  1 same Metaphone key, 0.5 keys one edit apart, 0 otherwise
   frequency log10(corpus count) scaled to [0, 1]
   context   language-model probability of the word in this sentence,
             normalised (softmax) over the competing candidates
6. Decision.  A correction is applied only when the best candidate is both
   good enough (``accept_score``) and clearly ahead of the runner-up
   (``accept_margin``).  Otherwise the original word is RETAINED and the
   candidates are shown to the user as an uncertain suggestion.

Every number used in the decision is stored in the returned ``evidence`` so
that the explanation component (explain.py) never has to invent a reason.
"""
from __future__ import annotations

import math
import re
from typing import Dict, List, Optional

from .candidates import CandidateGenerator
from .context import load_context_scorer
from .lexical import (describe_operations, lexical_similarity, osa_alignment,
                      phonetic_code, phonetic_similarity)
from .resources import Resources

TOKEN_RE = re.compile(
    r"(?P<url>https?://\S+|www\.\S+|[\w.+-]+@[\w-]+\.[\w.-]+)"
    r"|(?P<word>[^\W\d_]+(?:['’][^\W\d_]+)*)"
    r"|(?P<other>\w+)"
    r"|(?P<punct>[^\w\s])")

DEFAULT_CONFIG = {
    # --- ranking weights (sum to 1) -------------------------------------
    "w_lexical": 0.40,
    "w_phonetic": 0.10,
    "w_frequency": 0.10,
    "w_context": 0.40,
    "context_temperature": 3.0,  # >1 flattens the context probabilities
    # --- non-word decision ----------------------------------------------
    "accept_score": 0.45,      # minimum final score of the best candidate
    "accept_margin": 0.04,     # minimum lead over the runner-up
    "proper_noun_score": 0.75,  # stricter bar for capitalised unknown words
    # --- real-word decision ---------------------------------------------
    "realword_margin": 0.10,    # final(alternative) - final(original word)
    "realword_logodds": 3.0,    # ln P(alternative|context) - ln P(original|context)
    "realword_uncertain_logodds": 2.0,
    "realword_min_count": 3000000,  # corpus count needed for an edit-distance alternative
    # --- explanation ----------------------------------------------------
    "occlusion_window": 12,
}


class IntelligentSpellChecker(object):
    def __init__(self, resources: Optional[Resources] = None, scorer=None,
                 config: Optional[dict] = None, context: str = "auto"):
        self.res = resources or Resources()
        self.gen = CandidateGenerator(self.res)
        self.scorer = scorer or load_context_scorer(self.res, prefer=context)
        self.cfg = dict(DEFAULT_CONFIG)
        if config:
            self.cfg.update(config)

    # ------------------------------------------------------------ tokenising
    @staticmethod
    def tokenize(text: str) -> List[dict]:
        tokens = []
        for m in TOKEN_RE.finditer(text):
            tokens.append({"text": m.group(0), "start": m.start(), "end": m.end(),
                           "kind": m.lastgroup})
        return tokens

    @staticmethod
    def sentences(tokens: List[dict]) -> List[List[int]]:
        out, cur = [], []
        for i, t in enumerate(tokens):
            cur.append(i)
            if t["kind"] == "punct" and t["text"] in ".!?":
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
        return out

    # ---------------------------------------------------------- classifying
    def classify(self, text: str, sentence_initial: bool) -> dict:
        """Decide how a word token is treated before any candidate is generated."""
        lower = text.lower().replace("’", "'")
        base, suffix = lower, ""
        if lower.endswith("'s") and len(lower) > 2:
            base, suffix = lower[:-2], text[-2:]
        info = {"base": base, "suffix": suffix}
        if self.res.is_protected_term(lower) or self.res.is_protected_term(base):
            info.update(status="protected", reason="it is listed in the domain / user dictionary")
        elif self.res.in_lexicon(lower) or self.res.in_lexicon(base) or len(base) == 1:
            info.update(status="known", reason="it is in the lexicon")
        elif len(text) >= 2 and text.isupper():
            info.update(status="protected",
                        reason="it is written in capitals, which marks an abbreviation or acronym")
        elif any(c.isupper() for c in text[1:]):
            info.update(status="protected",
                        reason="it has a capital letter inside the word, which marks a product or brand name")
        elif text[0].isupper() and not sentence_initial:
            info.update(status="proper?",
                        reason="it is capitalised in the middle of a sentence, which marks a proper noun")
        elif text[0].isupper():
            # first word of a sentence: the capital letter is uninformative, so
            # the word may be a name or a typo.  It is held to the stricter bar.
            info.update(status="proper?", initial=True,
                        reason="it is not in the lexicon and, being capitalised, may be a name")
        else:
            info.update(status="unknown", reason="it is not in the lexicon")
        return info

    # --------------------------------------------------------------- scoring
    def _rank(self, typed: str, cand_words: List[dict], logp: Dict[str, float],
              include_original: bool) -> List[dict]:
        cfg = self.cfg
        entries = []
        pool = list(cand_words)
        if include_original:
            pool = [{"word": typed, "sources": ["the word as typed"], "distance": 0}] + pool
        temp = cfg["context_temperature"]
        top_lp = max(logp[c["word"]] for c in pool)
        z = sum(math.exp((logp[c["word"]] - top_lp) / temp) for c in pool)
        for c in pool:
            w = c["word"]
            distance, ops = osa_alignment(typed, w)
            feats = {
                "lexical": lexical_similarity(typed, w),
                "phonetic": phonetic_similarity(typed, w),
                "frequency": self.res.frequency_score(w),
                "context": math.exp((logp[w] - top_lp) / temp) / z,
            }
            contrib = {
                "lexical": cfg["w_lexical"] * feats["lexical"],
                "phonetic": cfg["w_phonetic"] * feats["phonetic"],
                "frequency": cfg["w_frequency"] * feats["frequency"],
                "context": cfg["w_context"] * feats["context"],
            }
            entries.append({
                "word": w,
                "is_original": include_original and w == typed,
                "sources": c["sources"],
                "edit_distance": distance,
                "operations": ops,
                "operations_text": describe_operations(ops),
                "phonetic_code": phonetic_code(w),
                "corpus_count": self.res.count(w),
                "context_logp": logp[w],
                "scores": feats,
                "contributions": contrib,
                "lexical_only": contrib["lexical"] + contrib["phonetic"] + contrib["frequency"],
                "final": sum(contrib.values()),
            })
        entries.sort(key=lambda e: -e["final"])
        for rank, e in enumerate(entries, 1):
            e["rank"] = rank
        return entries

    def _occlusion(self, words, index, masked, winner, rival) -> List[dict]:
        """Which context words make the model prefer ``winner`` over ``rival``?

        Each context word is hidden in turn; the drop in
        ln P(winner) - ln P(rival) is the amount of support that word gave.
        """
        win = self.cfg["occlusion_window"]
        positions = [j for j in range(max(0, index - win), min(len(words), index + win + 1))
                     if j != index and j not in masked and any(ch.isalpha() for ch in words[j])]
        if not positions:
            return []
        sets = [frozenset(masked)] + [frozenset(masked) | {j} for j in positions]
        res = self.scorer.score_batch(words, index, [winner, rival], sets)
        full = res[0][winner] - res[0][rival]
        out = []
        for j, r in zip(positions, res[1:]):
            out.append({"word": words[j], "position": j - index,
                        "support": full - (r[winner] - r[rival])})
        out.sort(key=lambda d: -d["support"])
        return out

    # ----------------------------------------------------------------- check
    def check(self, text: str, explain: bool = True) -> dict:
        from .explain import attach_explanations

        cfg = self.cfg
        tokens = self.tokenize(text)
        issues: List[dict] = []
        retained: List[dict] = []

        for sent in self.sentences(tokens):
            words = [tokens[i]["text"] for i in sent]
            infos: Dict[int, dict] = {}
            first_word_seen = False
            for pos, ti in enumerate(sent):
                t = tokens[ti]
                if t["kind"] != "word":
                    if t["kind"] in ("url", "other"):
                        first_word_seen = True
                    continue
                infos[pos] = self.classify(t["text"], sentence_initial=not first_word_seen)
                first_word_seen = True

            unknown = [p for p, inf in infos.items() if inf["status"] in ("unknown", "proper?")]
            context_words = list(words)          # updated as corrections are decided
            still_masked = set(unknown)

            # ------------------------------------------------ non-word stage
            for pos in unknown:
                inf, tok = infos[pos], tokens[sent[pos]]
                typed = inf["base"]
                masked = frozenset(p for p in unknown if p != pos)
                cands = self.gen.for_nonword(typed)
                proper = inf["status"] == "proper?"
                if not cands:
                    if proper:
                        retained.append(self._retained(tok, inf["reason"] + " and no similar dictionary word exists"))
                    else:
                        issues.append(self._issue(tok, sent[pos], "non-word", "retained", typed, [], None, {
                            "detection": "'%s' was flagged because %s." % (tok["text"], inf["reason"]),
                            "decision": "No dictionary word is within two edits or shares its pronunciation key, "
                                        "so there is no evidence for any particular correction.",
                            "masked_neighbours": [words[p] for p in masked]}, inf))
                    continue
                logp = self.scorer.score(words, pos, [c["word"] for c in cands], masked)
                ranked = self._rank(typed, cands, logp, include_original=False)
                top = ranked[0]
                second = ranked[1] if len(ranked) > 1 else None
                margin = top["final"] - (second["final"] if second else 0.0)
                bar = cfg["proper_noun_score"] if proper else cfg["accept_score"]
                confident = top["final"] >= bar and margin >= cfg["accept_margin"]
                if proper and top["edit_distance"] > 1:
                    confident = False
                if proper and not confident and not (inf.get("initial") and top["edit_distance"] <= 1):
                    retained.append(self._retained(
                        tok, inf["reason"] + "; the closest dictionary word '%s' scored %.2f, below the %.2f required "
                        "to overrule a capitalised word" % (top["word"], top["final"], bar)))
                    continue
                status = "corrected" if confident else "uncertain"
                evidence = {
                    "detection": "'%s' was flagged because %s." % (tok["text"], inf["reason"]),
                    "threshold_score": bar, "threshold_margin": cfg["accept_margin"],
                    "margin": margin,
                    "masked_neighbours": [words[p] for p in masked],
                    "lexical_only_winner": max(ranked, key=lambda e: e["lexical_only"])["word"],
                    "context_model": self.scorer.description,
                    "model_expects": self.scorer.top_predictions(words, pos, masked),
                }
                if second:
                    evidence["context_support"] = self._occlusion(words, pos, masked, top["word"], second["word"])
                    evidence["compared_with"] = second["word"]
                issues.append(self._issue(tok, sent[pos], "non-word", status, typed, ranked,
                                          top["word"], evidence, inf))
                if confident:
                    context_words[pos] = top["word"]
                    still_masked.discard(pos)

            # ----------------------------------------------- real-word stage
            masked = frozenset(still_masked)
            for pos, inf in infos.items():
                tok = tokens[sent[pos]]
                if inf["status"] != "known" or len(inf["base"]) < 2:
                    continue
                sentence_initial = not any(k < pos for k in infos)
                if tok["text"][0].isupper() and not sentence_initial:
                    continue            # capitalised mid-sentence: treated as a name
                typed = inf["base"]
                cands = self.gen.for_realword(typed, cfg["realword_min_count"])
                if not cands:
                    continue
                logp = self.scorer.score(context_words, pos, [typed] + [c["word"] for c in cands], masked)
                ranked = self._rank(typed, cands, logp, include_original=True)
                top = ranked[0]
                if top["is_original"]:
                    continue
                orig = [e for e in ranked if e["is_original"]][0]
                margin = top["final"] - orig["final"]
                logodds = top["context_logp"] - orig["context_logp"]
                if margin >= cfg["realword_margin"] and logodds >= cfg["realword_logodds"]:
                    status = "corrected"
                elif margin > 0 and logodds >= cfg["realword_uncertain_logodds"]:
                    status = "uncertain"
                else:
                    continue
                evidence = {
                    "detection": "'%s' is a valid dictionary word, but the language model finds '%s' %s times "
                                 "more likely in this sentence." % (tok["text"], top["word"], times(logodds)),
                    "threshold_margin": cfg["realword_margin"], "threshold_logodds": cfg["realword_logodds"],
                    "margin": margin, "logodds": logodds,
                    "masked_neighbours": [words[p] for p in masked],
                    "lexical_only_winner": max(ranked, key=lambda e: e["lexical_only"])["word"],
                    "context_model": self.scorer.description,
                    "model_expects": self.scorer.top_predictions(context_words, pos, masked),
                    "context_support": self._occlusion(context_words, pos, masked, top["word"], typed),
                    "compared_with": typed,
                }
                issues.append(self._issue(tok, sent[pos], "real-word", status, typed, ranked,
                                          top["word"], evidence, inf))

        issues.sort(key=lambda i: i["start"])
        for n, issue in enumerate(issues):
            issue["id"] = n
        if explain:
            attach_explanations(issues, self.cfg)
        corrected = self.apply(text, issues)
        return {"original": text, "corrected": corrected, "tokens": tokens,
                "issues": issues, "retained": retained,
                "context_model": self.scorer.description, "config": self.cfg}

    # --------------------------------------------------------------- helpers
    @staticmethod
    def _retained(tok, reason):
        return {"word": tok["text"], "start": tok["start"], "end": tok["end"],
                "reason": "'%s' was left unchanged because %s." % (tok["text"], reason)}

    @staticmethod
    def _issue(tok, token_index, kind, status, typed, ranked, recommended, evidence, inf):
        suffix = inf.get("suffix", "")
        for e in ranked:
            e["display"] = match_case(tok["text"][: len(tok["text"]) - len(suffix)], e["word"]) + suffix
        return {
            "token_index": token_index, "start": tok["start"], "end": tok["end"],
            "word": tok["text"], "typed": typed, "type": kind, "status": status,
            "recommended": None if recommended is None else
            match_case(tok["text"][: len(tok["text"]) - len(suffix)], recommended) + suffix,
            "recommended_word": recommended,
            "candidates": ranked, "evidence": evidence,
        }

    @staticmethod
    def apply(text: str, issues: List[dict], choices: Optional[Dict[int, str]] = None) -> str:
        """Apply the confident corrections (or the user's explicit choices)."""
        out, last = [], 0
        for issue in sorted(issues, key=lambda i: i["start"]):
            if choices is not None:
                replacement = choices.get(issue["id"])
            else:
                replacement = issue["recommended"] if issue["status"] == "corrected" else None
            if replacement is None:
                continue
            out.append(text[last:issue["start"]])
            out.append(replacement)
            last = issue["end"]
        out.append(text[last:])
        return "".join(out)


def times(log_ratio: float) -> str:
    """exp(log ratio) as a readable factor, e.g. 'about 20' or 'over 1,000'."""
    if log_ratio > math.log(1000):
        return "over 1,000"
    return "about %.0f" % math.exp(log_ratio)


def match_case(original: str, replacement: str) -> str:
    if len(original) > 1 and original.isupper():
        return replacement.upper()
    if original[:1].isupper():
        return replacement[:1].upper() + replacement[1:]
    return replacement
