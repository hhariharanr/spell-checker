"""Task B experiments: evidence records, explanation strategies, perturbation.

Usage:  python evaluation/evaluate_task_b.py

Outputs (evaluation/results/):
    task_b_evidence.csv          one row per candidate of every flagged word
    task_b_decisions.csv         one row per flagged word, with both explanations
    task_b_explanations.md       the generated explanations, readable
    task_b_strategy_metrics.json explanation-quality criteria for both strategies
    task_b_perturbation.md/.json contextual perturbation experiment
    task_b_report.md             summary of everything above

Explanation-quality criteria (all computed, none hand-assigned)
---------------------------------------------------------------
C1 decision consistency   the explanation accounts for the decision the system
                          actually took.  Strategy 1: the candidate that wins on
                          spelling evidence alone is the recommended one.
                          Strategy 2: the recommendation named in the
                          explanation is the system's, and the explanation says
                          "KEPT" exactly when the original word was kept.
C2 tie resolution         among flagged words whose two best candidates are tied
                          on spelling evidence (gap < 0.02) or where spelling
                          evidence favours a different word: the explanation
                          gives a reason that separates the recommended word.
C3 contextual relevance   the explanation cites at least one context word, and
                          every cited word is really in the sentence.
C4 faithfulness of the    (Strategy 2 only) independent re-computation:
   stated evidence        a. counterfactual claim - re-rank with the context
                             weight set to 0 and compare with the stated
                             "winner without context";
                          b. decisive-feature claim - remove each feature in
                             turn; the stated feature must be the one whose
                             removal shrinks the lead most;
                          c. cited-word test - hiding ALL cited context words
                             must reduce the language-model preference for the
                             recommended word more than hiding the same number
                             of non-cited words (averaged over all choices).
C5 linguistic correctness applying the stated edit operations to the typed word
                          reproduces the candidate exactly.
C6 calibration            share of WRONG recommendations that carry a warning
                          (confidence below "high"), and share of RIGHT ones
                          that are stated with high confidence.
"""
from __future__ import annotations

import csv
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

from metrics import aggregate, score_item  # noqa: E402
from spellcheck import IntelligentSpellChecker  # noqa: E402

RESULTS = os.path.join(HERE, "results")


def apply_operations(typed, ops):
    """Rebuild the intended word from the typed word and the stated operations."""
    out, i = [], 0
    for op in ops:
        out.append(typed[i:op["position"]])
        i = op["position"]
        if op["type"] == "transposition":
            out.append(op["intended"]); i += 2
        elif op["type"] == "substitution":
            out.append(op["intended"]); i += 1
        elif op["type"] == "insertion":
            i += 1
        else:
            out.append(op["intended"])
    out.append(typed[i:])
    return "".join(out)


def sentence_tokens(sc, text, issue):
    """Token list of the sentence that contains the issue, and the issue's index in it."""
    tokens = sc.tokenize(text)
    for sent in sc.sentences(tokens):
        if issue["token_index"] in sent:
            return [tokens[i]["text"] for i in sent], sent.index(issue["token_index"])
    raise ValueError("issue not found")


def cited_word_test(sc, text, issue, all_issues):
    """C4c: does hiding the cited words hurt more than hiding other words?"""
    claims = issue["explanations"]["combined"]["claims"]
    cited = claims.get("supporting_words") or []
    rival = claims.get("compared_with")
    if not cited or not rival:
        return None
    words, idx = sentence_tokens(sc, text, issue)
    # the sentence as the engine saw it: confident corrections applied
    by_tok = {i["token_index"]: i for i in all_issues}
    tokens = sc.tokenize(text)
    sent = [s for s in sc.sentences(tokens) if issue["token_index"] in s][0]
    masked = set()
    for pos, ti in enumerate(sent):
        other = by_tok.get(ti)
        if other is not None and other is not issue and other["type"] == "non-word":
            if other["status"] == "corrected" and issue["type"] == "real-word":
                words[pos] = other["recommended_word"]
            else:
                masked.add(pos)
    support = {s["word"]: s for s in issue["evidence"]["context_support"]}
    cited_pos = [idx + support[w]["position"] for w in cited]
    others = [j for j in range(len(words)) if j != idx and j not in cited_pos and j not in masked
              and any(ch.isalpha() for ch in words[j])]
    if len(others) < len(cited_pos):
        return None
    top = issue["recommended_word"]
    combos = list(itertools.combinations(others, len(cited_pos)))[:40]
    sets = [frozenset(masked), frozenset(masked | set(cited_pos))] + [frozenset(masked | set(c)) for c in combos]
    res = sc.scorer.score_batch(words, idx, [top, rival], sets)
    pref = [r[top] - r[rival] for r in res]
    drop_cited = pref[0] - pref[1]
    drop_random = sum(pref[0] - p for p in pref[2:]) / len(combos)
    return {"drop_cited": drop_cited, "drop_random": drop_random, "passed": drop_cited > drop_random}


def analyse_issue(sc, text, issue, all_issues, gold):
    """Evaluate both explanations of one flagged word against the criteria."""
    cfg = sc.cfg
    cands = issue["candidates"]
    lex, comb = issue["explanations"]["lexical"], issue["explanations"]["combined"]
    out = {"word": issue["word"], "type": issue["type"], "status": issue["status"],
           "recommended": issue["recommended_word"], "gold": gold}
    if not cands:
        return out
    top = cands[0]
    by_lex = sorted(cands, key=lambda c: -c["lexical_only"])
    gap = by_lex[0]["lexical_only"] - by_lex[1]["lexical_only"] if len(by_lex) > 1 else 1.0
    hard = gap < 0.02 or by_lex[0]["word"] != top["word"]
    claims = comb["claims"]
    text_comb = " ".join(comb["points"])
    out["correct"] = top["word"] in gold
    out["confidence"] = comb["confidence"]
    # C1
    out["c1_lexical"] = by_lex[0]["word"] == top["word"]
    out["c1_combined"] = (claims.get("recommended") == issue["recommended_word"]
                          and (("KEPT" in text_comb) == (issue["status"] != "corrected")))
    # C2
    out["hard_case"] = hard
    if hard:
        out["c2_lexical"] = False if by_lex[0]["word"] != top["word"] else not lex["claims"]["lexical_tie"]
        out["c2_combined"] = claims.get("decisive_factor") == "context" or bool(claims.get("supporting_words"))
    # C3
    sent_words = [w.lower() for w in sentence_tokens(sc, text, issue)[0]]
    cited = claims.get("supporting_words") or []
    out["c3_lexical"] = False
    out["c3_combined"] = bool(cited) and all(w.lower() in sent_words for w in cited)
    # C4a counterfactual
    no_ctx = {c["word"]: c["final"] - c["contributions"]["context"] for c in cands}
    stated = claims.get("winner_without_context")
    if stated is not None:      # no claim is made when there is only one candidate
        out["c4a"] = stated in no_ctx and no_ctx[stated] >= max(no_ctx.values()) - 1e-9
    # C4b decisive feature
    rival = [c for c in cands if c["word"] == claims.get("compared_with")]
    if rival:
        rival = rival[0]
        shrink = {k: top["contributions"][k] - rival["contributions"][k] for k in top["contributions"]}
        out["c4b"] = max(shrink, key=lambda k: shrink[k]) == claims.get("decisive_factor")
    # C4c cited words
    test = cited_word_test(sc, text, issue, all_issues)
    if test:
        out["c4c"] = test["passed"]
        out["c4c_drop_cited"] = round(test["drop_cited"], 3)
        out["c4c_drop_random"] = round(test["drop_random"], 3)
    # C5
    out["c5"] = all(c["is_original"] or apply_operations(issue["typed"], c["operations"]) == c["word"]
                    for c in cands)
    return out


def rate(rows, key):
    vals = [r[key] for r in rows if key in r and r[key] is not None]
    return {"passed": sum(bool(v) for v in vals), "of": len(vals),
            "rate": round(sum(bool(v) for v in vals) / len(vals), 3) if vals else None}


def gold_for(item, issue, sc):
    orig = [t for t in sc.tokenize(item["original"]) if t["kind"] == "word"]
    gold = [t["text"] for t in sc.tokenize(item["expected"]) if t["kind"] == "word"]
    for o, g in zip(orig, gold):
        if o["start"] == issue["start"]:
            return [g.lower()] + [a.lower() for a in item.get("acceptable", {}).get(o["text"], [])]
    return []


def main():
    os.makedirs(RESULTS, exist_ok=True)
    sc = IntelligentSpellChecker()
    data = json.load(open(os.path.join(HERE, "dataset_task_b.json"), encoding="utf-8"))
    evidence_rows, decision_rows, analyses, counts, md = [], [], [], [], ["# Task B: generated explanations", ""]
    by_cat = {}
    for item in data["items"]:
        result = sc.check(item["original"])
        c = score_item(sc.tokenize, item, result)
        counts.append(c)
        by_cat.setdefault(item["category"], []).append(c)
        md += ["## %s (%s)" % (item["id"], item["category"]), "",
               "- original: %s" % item["original"], "- expected: %s" % item["expected"]
               + (" (also acceptable: %s)" % json.dumps(item["acceptable"]) if item.get("acceptable") else ""),
               "- output:   %s" % result["corrected"], ""]
        if not result["issues"]:
            md += ["No word was flagged.", ""]
        for kept in result["retained"]:
            md += ["Retained: %s" % kept["reason"], ""]
        for issue in result["issues"]:
            gold = gold_for(item, issue, sc)
            a = analyse_issue(sc, item["original"], issue, result["issues"], gold)
            a.update(id=item["id"], category=item["category"])
            analyses.append(a)
            for cand in issue["candidates"]:
                evidence_rows.append({
                    "sentence_id": item["id"], "category": item["category"], "sentence": item["original"],
                    "original_word": issue["word"], "error_type": issue["type"], "decision": issue["status"],
                    "rank": cand["rank"], "candidate": cand["word"], "edit_distance": cand["edit_distance"],
                    "lexical_similarity": round(cand["scores"]["lexical"], 4),
                    "phonetic_similarity": cand["scores"]["phonetic"],
                    "frequency_score": round(cand["scores"]["frequency"], 4),
                    "context_log_probability": round(cand["context_logp"], 4),
                    "contextual_relevance": round(cand["scores"]["context"], 4),
                    "lexical_only_score": round(cand["lexical_only"], 4),
                    "final_score": round(cand["final"], 4),
                    "recommended": issue["recommended_word"], "expected": "|".join(gold)})
            decision_rows.append({
                "sentence_id": item["id"], "category": item["category"], "sentence": item["original"],
                "original_word": issue["word"], "error_type": issue["type"], "decision": issue["status"],
                "recommended": issue["recommended_word"], "expected": "|".join(gold),
                "recommendation_correct": a.get("correct"), "confidence": a.get("confidence"),
                "candidates": "; ".join("%s=%.3f" % (c["word"], c["final"]) for c in issue["candidates"][:6]),
                "explanation_lexical": " ".join(issue["explanations"]["lexical"]["points"]),
                "explanation_combined": " ".join(issue["explanations"]["combined"]["points"])})
            md += ["### '%s' (%s, %s) -> %s; expected %s" % (
                issue["word"], issue["type"], issue["status"], issue["recommended_word"], " / ".join(gold) or "no change"), "",
                "| rank | candidate | edits | lexical | phonetic | frequency | context | final |", "|---|---|---|---|---|---|---|---|"]
            for cand in issue["candidates"][:6]:
                md.append("| %d | %s | %d | %.2f | %.1f | %.2f | %.2f | %.3f |" % (
                    cand["rank"], cand["word"], cand["edit_distance"], cand["scores"]["lexical"],
                    cand["scores"]["phonetic"], cand["scores"]["frequency"], cand["scores"]["context"], cand["final"]))
            md += ["", "**Strategy 1 (lexical only)**", ""] + ["- " + p for p in issue["explanations"]["lexical"]["points"]]
            md += ["", "**Strategy 2 (lexical + context)**", ""] + ["- " + p for p in issue["explanations"]["combined"]["points"]] + [""]

    for name, rows in (("task_b_evidence.csv", evidence_rows), ("task_b_decisions.csv", decision_rows)):
        with open(os.path.join(RESULTS, name), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader(); w.writerows(rows)
    with open(os.path.join(RESULTS, "task_b_explanations.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")

    scored = [a for a in analyses if "c1_lexical" in a]
    # C6 uses every flagged word of the Task A and Task B datasets together,
    # because Task B alone contains too few wrong recommendations.
    pool = [dict(a, applied=a["status"] == "corrected") for a in scored]
    task_a = json.load(open(os.path.join(HERE, "dataset_task_a.json"), encoding="utf-8"))["items"]
    for item in task_a:
        result = sc.check(item["original"])
        for issue in result["issues"]:
            if issue["candidates"]:
                gold = gold_for(item, issue, sc)
                pool.append({"id": item["id"], "word": issue["word"], "recommended": issue["recommended_word"],
                             "correct": issue["recommended_word"] in gold, "applied": issue["status"] == "corrected",
                             "confidence": issue["explanations"]["combined"]["confidence"]})
    wrong = [a for a in pool if not a["correct"]]
    right = [a for a in pool if a["correct"]]
    metrics = {
        "flagged_words": len(analyses), "with_candidates": len(scored),
        "hard_cases": sum(a["hard_case"] for a in scored),
        "strategy_1_lexical": {"C1_decision_consistency": rate(scored, "c1_lexical"),
                               "C2_tie_resolution": rate(scored, "c2_lexical"),
                               "C3_contextual_relevance": rate(scored, "c3_lexical")},
        "strategy_2_combined": {"C1_decision_consistency": rate(scored, "c1_combined"),
                                "C2_tie_resolution": rate(scored, "c2_combined"),
                                "C3_contextual_relevance": rate(scored, "c3_combined"),
                                "C4a_counterfactual_claim": rate(scored, "c4a"),
                                "C4b_decisive_feature_claim": rate(scored, "c4b"),
                                "C4c_cited_words_beat_random": rate(scored, "c4c")},
        "C5_edit_operations_reproduce_candidate": rate(scored, "c5"),
        "C6_calibration": {
            "wrong_recommendations": len(wrong),
            "wrong_with_warning": sum(a["confidence"] != "high" for a in wrong),
            "wrong_stated_with_high_confidence": [a["id"] + ":" + a["word"] + "->" + str(a["recommended"]) for a in wrong if a["confidence"] == "high"],
            "wrong_and_applied_automatically": [a["id"] + ":" + a["word"] + "->" + str(a["recommended"]) + " (" + a["confidence"] + ")" for a in wrong if a["applied"]],
            "right_recommendations": len(right),
            "right_with_high_confidence": sum(a["confidence"] == "high" for a in right),
            "by_confidence": {level: {"right": sum(a["correct"] for a in pool if a["confidence"] == level),
                                      "wrong": sum(not a["correct"] for a in pool if a["confidence"] == level)}
                              for level in ("high", "medium", "low")}},
        "spell_checking_on_task_b": aggregate(counts),
        "per_issue": analyses,
    }
    with open(os.path.join(RESULTS, "task_b_strategy_metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2)

    # ------------------------------------------------ perturbation experiment
    pairs = json.load(open(os.path.join(HERE, "perturbation_pairs.json"), encoding="utf-8"))["pairs"]
    pert, pmd = [], ["# Contextual perturbation experiment", ""]
    for pair in pairs:
        entry = {"id": pair["id"], "target": pair["target"], "contexts": []}
        for key in ("a", "b"):
            text, expected = pair[key]["text"], pair[key]["expected"]
            result = sc.check(text)
            issue = [i for i in result["issues"] if i["word"].lower() == pair["target"]]
            if issue:
                issue = issue[0]
                output = issue["recommended_word"] if issue["status"] == "corrected" else pair["target"]
                ctx = {"text": text, "expected": expected, "flagged": True, "decision": issue["status"],
                       "top_candidate": issue["recommended_word"], "output": output,
                       "ranking": [(c["word"], round(c["scores"]["lexical"], 2), round(c["scores"]["context"], 2),
                                    round(c["final"], 3)) for c in issue["candidates"][:4]],
                       "confidence": issue["explanations"]["combined"]["confidence"],
                       "lexical_only_winner": issue["evidence"]["lexical_only_winner"],
                       "explanation_lexical": issue["explanations"]["lexical"]["points"],
                       "explanation_combined": issue["explanations"]["combined"]["points"]}
            else:
                ctx = {"text": text, "expected": expected, "flagged": False, "decision": "not flagged",
                       "top_candidate": pair["target"], "output": pair["target"], "ranking": [],
                       "confidence": None, "lexical_only_winner": pair["target"], "explanation_lexical": [], "explanation_combined": []}
            ctx["correct"] = ctx["output"] == expected
            entry["contexts"].append(ctx)
        a, b = entry["contexts"]
        entry["recommendation_changed"] = a["top_candidate"] != b["top_candidate"] or a["flagged"] != b["flagged"]
        entry["lexical_explanation_changed"] = a["explanation_lexical"] != b["explanation_lexical"]
        # the word that spelling evidence alone would pick, in each context
        entry["lexical_only_winner"] = [a["lexical_only_winner"], b["lexical_only_winner"]]
        entry["lexical_evidence_changed"] = a["lexical_only_winner"] != b["lexical_only_winner"]
        entry["combined_explanation_changed"] = a["explanation_combined"] != b["explanation_combined"]
        entry["both_correct"] = a["correct"] and b["correct"]
        pert.append(entry)
        pmd += ["## %s: target word '%s'" % (pair["id"], pair["target"]), ""]
        for label, ctx in zip("AB", entry["contexts"]):
            pmd += ["**Context %s:** %s  " % (label, ctx["text"]),
                    "expected: %s; decision: %s; top candidate: %s; output: %s; %s  " % (
                        ctx["expected"], ctx["decision"], ctx["top_candidate"], ctx["output"],
                        "CORRECT" if ctx["correct"] else "WRONG"),
                    "ranking (word, lexical, context, final): %s" % ctx["ranking"], ""]
            if ctx["flagged"]:
                pmd += ["Strategy 1:"] + ["- " + p for p in ctx["explanation_lexical"]]
                pmd += ["", "Strategy 2:"] + ["- " + p for p in ctx["explanation_combined"]] + [""]
        pmd += ["Recommendation changed with context: %s. Strategy 1 explanation changed: %s. Strategy 2 explanation changed: %s." % (
            entry["recommendation_changed"], entry["lexical_explanation_changed"], entry["combined_explanation_changed"]), ""]
    with open(os.path.join(RESULTS, "task_b_perturbation.json"), "w", encoding="utf-8") as fh:
        json.dump(pert, fh, indent=2)
    with open(os.path.join(RESULTS, "task_b_perturbation.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(pmd) + "\n")

    # ------------------------------------------------------ challenging cases
    cases = json.load(open(os.path.join(HERE, "challenging_cases.json"), encoding="utf-8"))["cases"]
    fmd = ["# Failure and challenging cases: evidence and explanations", ""]
    for case in cases:
        result = sc.check(case["text"])
        fmd += ["## %s (from %s)" % (case["id"], case["source"]), "", "- input:    %s" % case["text"],
                "- expected: %s" % case["expected"], "- output:   %s" % result["corrected"], ""]
        if not result["issues"]:
            fmd += ["No word was flagged, so no explanation was produced.", ""]
        for kept in result["retained"]:
            fmd += ["Retained: %s" % kept["reason"], ""]
        for issue in result["issues"]:
            fmd += ["### '%s' (%s, %s) -> %s, confidence %s" % (
                issue["word"], issue["type"], issue["status"], issue["recommended_word"],
                issue["explanations"]["combined"].get("confidence")), ""]
            fmd += ["candidates (word, edits, lexical, context, absolute LM probability, final): " + "; ".join(
                "%s %d %.2f %.2f %.5f %.3f" % (c["word"], c["edit_distance"], c["scores"]["lexical"], c["scores"]["context"],
                                               __import__("math").exp(c["context_logp"]), c["final"])
                for c in issue["candidates"][:6]), ""]
            if issue["evidence"].get("model_expects"):
                fmd += ["language model's own top guesses: " + ", ".join(
                    "%s (%.2f)" % (g["word"], g["probability"]) for g in issue["evidence"]["model_expects"]), ""]
            fmd += ["Strategy 1:"] + ["- " + p for p in issue["explanations"]["lexical"]["points"]]
            fmd += ["", "Strategy 2:"] + ["- " + p for p in issue["explanations"]["combined"]["points"]] + [""]
    with open(os.path.join(RESULTS, "task_b_failure_cases.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(fmd) + "\n")

    # ---------------------------------------------------------------- summary
    def line(label, r):
        return "| %s | %s |" % (label, "n/a" if r["rate"] is None else "%d/%d (%.0f%%)" % (r["passed"], r["of"], 100 * r["rate"]))
    s1, s2 = metrics["strategy_1_lexical"], metrics["strategy_2_combined"]
    m = metrics["spell_checking_on_task_b"]
    rep = ["# Task B summary", "",
           "Spell checking on the 21 sentences: precision %.3f, recall %.3f, F1 %.3f, correction accuracy %.3f, false correction rate %.3f."
           % (m["precision"], m["recall"], m["f1"], m["correction_accuracy"], m["false_correction_rate"]), "",
           "%d words flagged, %d with candidates, %d of them hard cases (spelling evidence tied or pointing elsewhere)."
           % (metrics["flagged_words"], metrics["with_candidates"], metrics["hard_cases"]), "",
           "| Criterion | Strategy 1 (lexical) | Strategy 2 (lexical + context) |", "|---|---|---|"]
    for key, label in (("C1_decision_consistency", "C1 decision consistency"), ("C2_tie_resolution", "C2 tie resolution (hard cases)"),
                       ("C3_contextual_relevance", "C3 contextual relevance")):
        a, b = s1[key], s2[key]
        rep.append("| %s | %d/%d | %d/%d |" % (label, a["passed"], a["of"], b["passed"], b["of"]))
    rep += ["", "| Faithfulness checks, Strategy 2 | Result |", "|---|---|",
            line("C4a counterfactual claim verified", s2["C4a_counterfactual_claim"]),
            line("C4b decisive-feature claim verified", s2["C4b_decisive_feature_claim"]),
            line("C4c cited words matter more than other words", s2["C4c_cited_words_beat_random"]),
            line("C5 edit operations reproduce the candidate", metrics["C5_edit_operations_reproduce_candidate"]), ""]
    cal = metrics["C6_calibration"]
    rep += ["C6 calibration (flagged words of Task A and Task B together): %d of %d wrong top candidates carried a caution; %d of %d right ones were stated with high confidence. Wrong and stated with high confidence: %s. Wrong and applied automatically: %s."
            % (cal["wrong_with_warning"], cal["wrong_recommendations"], cal["right_with_high_confidence"],
               cal["right_recommendations"], ", ".join(cal["wrong_stated_with_high_confidence"]) or "none",
               ", ".join(cal["wrong_and_applied_automatically"]) or "none"), "",
            "| Stated confidence | Top candidate right | Top candidate wrong |", "|---|---|---|"]
    rep += ["| %s | %d | %d |" % (k, v["right"], v["wrong"]) for k, v in cal["by_confidence"].items()] + ["",
            "## Per flagged word", "", "| id | word | type | decision | recommended | expected | correct | confidence | S1 accounts | hard |", "|---|---|---|---|---|---|---|---|---|---|"]
    for a in analyses:
        rep.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            a["id"], a["word"], a["type"], a["status"], a["recommended"], "/".join(a["gold"]) or "no change",
            a.get("correct"), a.get("confidence"), a.get("c1_lexical"), a.get("hard_case")))
    rep += ["", "## Perturbation experiment", "",
            "| pair | target | context A -> output (expected) | context B -> output (expected) | recommendation changed | winner on spelling evidence alone (A / B) | S2 explanation changed | both correct |", "|---|---|---|---|---|---|---|---|"]
    for e in pert:
        a, b = e["contexts"]
        rep.append("| %s | %s | %s (%s) | %s (%s) | %s | %s | %s | %s |" % (
            e["id"], e["target"], a["output"], a["expected"], b["output"], b["expected"],
            e["recommendation_changed"], " / ".join(e["lexical_only_winner"]), e["combined_explanation_changed"], e["both_correct"]))
    with open(os.path.join(RESULTS, "task_b_report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(rep) + "\n")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
