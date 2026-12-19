"""Explanation generation.

The explanations are assembled ONLY from the evidence record that the engine
stored while it was making the decision (candidate scores, edit operations,
language-model probabilities, thresholds, occlusion results).  Nothing is
looked up again and nothing is written by a generative model, so an
explanation cannot cite a reason that played no part in the decision.

Two strategies are produced for every flagged word so they can be compared:

Strategy 1 "lexical"   - spelling evidence only: edit operations, lexical
                         similarity, pronunciation key, word frequency.
Strategy 2 "combined"  - the same spelling evidence plus the contextual
                         evidence: language-model preference, the context words
                         that carry it, the per-feature breakdown of the lead
                         over the runner-up, a counterfactual ("without context
                         the choice would have been ...") and an explicit
                         statement of uncertainty.

Each explanation also carries machine-readable ``claims``.  The evaluation
script re-computes them independently to measure faithfulness.
"""
from __future__ import annotations

import math
from typing import List, Optional

from .engine import times

FEATURE_NAMES = {
    "lexical": "spelling similarity",
    "phonetic": "pronunciation",
    "frequency": "word frequency",
    "context": "fit with the sentence",
}


def _pct(x: float) -> str:
    return "%.0f%%" % (100.0 * x)


def _runner_up(issue: dict) -> Optional[dict]:
    """The candidate the recommendation has to beat."""
    cands = issue["candidates"]
    if issue["type"] == "real-word":
        return [c for c in cands if c["is_original"]][0]
    return cands[1] if len(cands) > 1 else None


def _gap_breakdown(top: dict, other: dict) -> dict:
    return {k: top["contributions"][k] - other["contributions"][k] for k in FEATURE_NAMES}


def _spelling_sentence(issue: dict, cand: dict) -> str:
    if cand.get("is_original"):
        return "'%s' is the word as typed" % cand["word"]
    n = cand["edit_distance"]
    text = "'%s' is %d edit%s away from '%s' (%s), a spelling similarity of %.2f" % (
        cand["word"], n, "" if n == 1 else "s", issue["typed"], cand["operations_text"],
        cand["scores"]["lexical"])
    ph = cand["scores"]["phonetic"]
    if ph == 1.0:
        text += "; both words have the pronunciation key %s" % cand["phonetic_code"]
    elif ph == 0.5:
        text += "; the pronunciation keys are close"
    return text


# --------------------------------------------------------------------------
def lexical_explanation(issue: dict, cfg: dict) -> dict:
    """Strategy 1: explain the recommendation from spelling evidence alone."""
    cands = issue["candidates"]
    if not cands:
        return {"strategy": "lexical", "points": [issue["evidence"]["detection"],
                issue["evidence"]["decision"]], "claims": {"accounts_for_decision": True}}
    top = cands[0]
    by_lex = sorted(cands, key=lambda c: -c["lexical_only"])
    lex_top = by_lex[0]
    lex_second = by_lex[1] if len(by_lex) > 1 else None
    accounts = lex_top["word"] == top["word"]
    lex_gap = (lex_top["lexical_only"] - lex_second["lexical_only"]) if lex_second else None
    tie = lex_gap is not None and lex_gap < 0.02

    points = []
    if issue["type"] == "non-word":
        points.append("Why flagged: " + issue["evidence"]["detection"])
    else:
        points.append("Why flagged: '%s' is spelled correctly, so spelling evidence alone gives "
                      "no reason to flag it." % issue["word"])
    points.append("Spelling evidence for '%s': %s." % (top["word"], _spelling_sentence(issue, top)))
    if accounts and lex_second:
        points.append("Why this candidate: on spelling evidence alone (similarity, pronunciation, frequency) "
                      "'%s' scores %.3f and the next candidate '%s' scores %.3f."
                      % (top["word"], top["lexical_only"], lex_second["word"], lex_second["lexical_only"]))
        if tie:
            points.append("Limitation: the two candidates are practically tied on spelling "
                          "(gap %.3f), so spelling evidence cannot say which one was intended." % lex_gap)
    elif not accounts:
        points.append("Limitation: on spelling evidence alone '%s' (%.3f) ranks above the recommended '%s' "
                      "(%.3f). Spelling evidence therefore does NOT account for this recommendation."
                      % (lex_top["word"], lex_top["lexical_only"], top["word"], top["lexical_only"]))
    return {"strategy": "lexical", "points": points,
            "claims": {"accounts_for_decision": accounts, "lexical_winner": lex_top["word"],
                       "lexical_tie": bool(tie)}}


# --------------------------------------------------------------------------
def combined_explanation(issue: dict, cfg: dict) -> dict:
    """Strategy 2: spelling + context, with breakdown, counterfactual, uncertainty."""
    ev = issue["evidence"]
    cands = issue["candidates"]
    if not cands:
        return {"strategy": "combined", "confidence": "none",
                "points": ["Why flagged: " + ev["detection"],
                           "Decision: the word is kept as typed. " + ev["decision"],
                           "Uncertainty: the word may be a rare or technical term that the lexicon does not "
                           "contain. Use 'Add to dictionary' if it is correct."],
                "claims": {}}
    top = cands[0]
    other = _runner_up(issue)
    points: List[str] = ["Why flagged: " + ev["detection"]]

    # ---- evidence for the recommendation
    points.append("Spelling evidence: %s." % _spelling_sentence(issue, top))
    ctx = "Context evidence: %s gives '%s' %s of the probability shared by the %d competing words" % (
        ev["context_model"], top["word"], _pct(top["scores"]["context"]), len(cands))
    if other:
        ctx += " ('%s' gets %s)" % (other["word"], _pct(other["scores"]["context"]))
    ctx += "."
    supporters = [s for s in ev.get("context_support", []) if s["support"] >= 0.3][:3]
    if supporters and other:
        ctx += " Hiding each context word in turn shows that the words that most favour '%s' over '%s' are %s." % (
            top["word"], other["word"],
            ", ".join("'%s' (%s times)" % (s["word"], times(s["support"])) for s in supporters))
    points.append(ctx)

    # ---- why preferred over the competitor
    claims = {"recommended": top["word"], "supporting_words": [s["word"] for s in supporters]}
    if other:
        gap = _gap_breakdown(top, other)
        total = top["final"] - other["final"]
        decisive = max(gap, key=lambda k: gap[k])
        parts = ", ".join("%s %+.3f" % (FEATURE_NAMES[k], gap[k]) for k in FEATURE_NAMES)
        points.append("Why '%s' rather than '%s': final score %.3f against %.3f (lead %.3f). "
                      "The lead is made up of: %s. The largest part comes from %s."
                      % (top["word"], other["word"], top["final"], other["final"], total, parts,
                         FEATURE_NAMES[decisive]))
        no_ctx = ev["lexical_only_winner"]
        if no_ctx != top["word"]:
            points.append("Counterfactual: if the sentence context were ignored, '%s' would have ranked first. "
                          "The recommendation exists because of the context." % no_ctx)
        else:
            points.append("Counterfactual: '%s' also ranks first when the sentence context is ignored, "
                          "so the context confirms the choice rather than creating it." % top["word"])
        claims.update(decisive_factor=decisive, winner_without_context=no_ctx,
                      compared_with=other["word"], lead=total)

    points.append("Ranking formula: final = %.2f x spelling similarity + %.2f x pronunciation + "
                  "%.2f x word frequency + %.2f x fit with the sentence."
                  % (cfg["w_lexical"], cfg["w_phonetic"], cfg["w_frequency"], cfg["w_context"]))

    # ---- uncertainty
    warnings = []
    margin = ev.get("margin", 0.0)
    need = ev.get("threshold_margin", 0.0)
    if issue["status"] == "uncertain":
        if issue["type"] == "non-word":
            reason = []
            if top["final"] < ev["threshold_score"]:
                reason.append("its score %.2f is below the required %.2f" % (top["final"], ev["threshold_score"]))
            if margin < need:
                reason.append("its lead of %.3f over the next candidate is below the required %.2f"
                              % (margin, need))
            warnings.append("The original word is KEPT: '%s' is only a suggestion because %s."
                            % (top["word"], " and ".join(reason) or "the evidence is weak"))
        else:
            warnings.append("The original word is KEPT: the language model prefers '%s' by a factor of %s, "
                            "and a correctly spelled word is changed only when that factor is at least %.0f "
                            "and the final-score lead is at least %.2f (here %.3f)."
                            % (top["word"], times(ev["logodds"]), math.exp(ev["threshold_logodds"]),
                               need, margin))
    elif margin < 2 * need:
        warnings.append("The lead over the next candidate (%.3f) is less than twice the required %.2f; "
                        "treat the correction as probable, not certain." % (margin, need))
    if ev.get("masked_neighbours"):
        warnings.append("Also misspelled nearby: %s. Such words are hidden from the language "
                        "model, so less context than usual was available."
                        % ", ".join("'%s'" % w for w in ev["masked_neighbours"]))
    if other and not supporters:
        warnings.append("No single context word clearly separates '%s' from '%s'; the choice rests "
                        "mainly on spelling and word frequency." % (top["word"], other["word"]))
    expects = [p["word"] for p in ev.get("model_expects", [])]
    absolute = math.exp(top["context_logp"])
    if expects and top["word"] not in expects and absolute < 0.01:
        warnings.append("The context score is relative to the listed candidates only. In absolute terms the "
                        "language model gives '%s' a probability of %.4f here; the words it expects most are "
                        "%s. The intended word may not be among the candidates."
                        % (top["word"], absolute, ", ".join("'%s'" % w for w in expects[:3])))
    if issue["status"] == "uncertain" or len(warnings) >= 2:
        confidence = "low"
    elif warnings:
        confidence = "medium"
    else:
        confidence = "high"
    points.append("Uncertainty (%s confidence): %s" % (
        confidence, " ".join(warnings) if warnings else
        "the best candidate is clearly ahead on the combined evidence and the context supports it."))
    claims.update(confidence=confidence, warnings=len(warnings), absolute_probability=absolute)
    return {"strategy": "combined", "confidence": confidence, "points": points, "claims": claims}


def attach_explanations(issues: List[dict], cfg: dict) -> None:
    for issue in issues:
        issue["explanations"] = {"lexical": lexical_explanation(issue, cfg),
                                 "combined": combined_explanation(issue, cfg)}
