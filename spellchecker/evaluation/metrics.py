"""Evaluation metrics shared by every experiment.

All metrics are computed per WORD TOKEN.  The original sentence, the expected
(gold) sentence and the system output have the same number of tokens because
the datasets contain only word-for-word errors.

For every word token:
    is_error  = original token != expected token
    flagged   = the system highlighted the token (confident OR uncertain)
    changed   = system output token != original token

    TP = is_error and flagged          FP = not is_error and flagged
    FN = is_error and not flagged

    detection precision   = TP / (TP + FP)
    detection recall      = TP / (TP + FN)
    detection F1          = 2 * P * R / (P + R)
    correction accuracy   = (# errors whose output token is an accepted
                             correction) / (# errors)
    false correction rate = (# correct tokens that the system changed)
                            / (# correct tokens)
"""
from __future__ import annotations

from typing import Dict, List, Optional


def word_tokens(checker_cls, text: str) -> List[dict]:
    return [t for t in checker_cls.tokenize(text) if t["kind"] == "word"]


def score_item(tokenize, item: dict, result: dict) -> dict:
    orig = [t for t in tokenize(item["original"]) if t["kind"] == "word"]
    gold = [t["text"] for t in tokenize(item["expected"]) if t["kind"] == "word"]
    out = [t["text"] for t in tokenize(result["corrected"]) if t["kind"] == "word"]
    assert len(orig) == len(gold), "dataset item %s is not token-aligned" % item["id"]
    if len(out) != len(orig):          # a correction changed the token count
        out = [t["text"] for t in orig]
    flagged = set(i["start"] for i in result["issues"])
    alternatives = {k.lower(): [a.lower() for a in v]
                    for k, v in item.get("acceptable", {}).items()}
    c = dict(tp=0, fp=0, fn=0, errors=0, corrected_ok=0, correct_tokens=0, false_corrections=0)
    details = []
    for o, g, s in zip(orig, gold, out):
        is_error = o["text"] != g
        is_flagged = o["start"] in flagged
        changed = s != o["text"]
        if is_error:
            c["errors"] += 1
            ok = s.lower() == g.lower() or s.lower() in alternatives.get(o["text"].lower(), [])
            c["corrected_ok"] += int(ok)
            c["tp" if is_flagged else "fn"] += 1
            details.append({"word": o["text"], "expected": g, "output": s,
                            "detected": is_flagged, "corrected": ok})
        else:
            c["correct_tokens"] += 1
            c["fp"] += int(is_flagged)
            c["false_corrections"] += int(changed)
            if is_flagged or changed:
                details.append({"word": o["text"], "expected": g, "output": s,
                                "detected": is_flagged, "corrected": not changed,
                                "false_alarm": True})
    c["details"] = details
    return c


def aggregate(counts: List[dict]) -> Dict[str, Optional[float]]:
    tot = {k: sum(c[k] for c in counts) for k in
           ("tp", "fp", "fn", "errors", "corrected_ok", "correct_tokens", "false_corrections")}
    p = tot["tp"] / (tot["tp"] + tot["fp"]) if tot["tp"] + tot["fp"] else None
    r = tot["tp"] / (tot["tp"] + tot["fn"]) if tot["tp"] + tot["fn"] else None
    f1 = 2 * p * r / (p + r) if p and r else (0.0 if p is not None and r is not None else None)
    tot.update(
        precision=p, recall=r, f1=f1,
        correction_accuracy=tot["corrected_ok"] / tot["errors"] if tot["errors"] else None,
        false_correction_rate=tot["false_corrections"] / tot["correct_tokens"] if tot["correct_tokens"] else None)
    return tot
