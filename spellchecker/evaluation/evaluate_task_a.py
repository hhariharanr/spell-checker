"""Task A evaluation: proposed spell checker against the conventional baseline.

Usage:  python evaluation/evaluate_task_a.py

Writes evaluation/results/task_a_metrics.json, task_a_predictions.csv and
task_a_report.md.  Metric definitions are in evaluation/metrics.py.
"""
from __future__ import annotations

import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

from metrics import aggregate, score_item  # noqa: E402
from spellcheck import BaselineSpellChecker, IntelligentSpellChecker  # noqa: E402
from spellcheck.context import NgramContextScorer  # noqa: E402

RESULTS = os.path.join(HERE, "results")
METRICS = ["precision", "recall", "f1", "correction_accuracy", "false_correction_rate"]


def fmt(x):
    return "n/a" if x is None else "%.3f" % x


def main():
    os.makedirs(RESULTS, exist_ok=True)
    data = json.load(open(os.path.join(HERE, "dataset_task_a.json"), encoding="utf-8"))
    items = data["items"]
    proposed = IntelligentSpellChecker()
    systems = [
        ("Baseline (dictionary + edit distance)", BaselineSpellChecker(proposed.res)),
        ("Proposed, bigram context", IntelligentSpellChecker(proposed.res, scorer=NgramContextScorer(proposed.res))),
        ("Proposed, %s" % proposed.scorer.description, proposed),
    ]
    tokenize = IntelligentSpellChecker.tokenize
    metrics, rows = {}, []
    for name, system in systems:
        counts, by_cat = [], {}
        for item in items:
            result = system.check(item["original"])
            c = score_item(tokenize, item, result)
            counts.append(c)
            by_cat.setdefault(item["category"], []).append(c)
            rows.append({"system": name, "id": item["id"], "category": item["category"],
                         "original": item["original"], "expected": item["expected"],
                         "output": result["corrected"],
                         "exact_match": result["corrected"] == item["expected"],
                         "flagged": "; ".join("%s->%s (%s)" % (i["word"], i["recommended"], i["status"])
                                              for i in result["issues"])})
        metrics[name] = {"overall": aggregate(counts),
                         "by_category": {k: aggregate(v) for k, v in by_cat.items()},
                         "sentences_exactly_right": sum(r["exact_match"] for r in rows if r["system"] == name)}

    with open(os.path.join(RESULTS, "task_a_metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2)
    with open(os.path.join(RESULTS, "task_a_predictions.csv"), "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    lines = ["# Task A results", "",
             "%d sentences, %d word tokens, %d of them errors." % (
                 len(items), metrics[systems[0][0]]["overall"]["errors"] + metrics[systems[0][0]]["overall"]["correct_tokens"],
                 metrics[systems[0][0]]["overall"]["errors"]), "",
             "| System | Precision | Recall | F1 | Correction accuracy | False correction rate | Sentences exactly right |",
             "|---|---|---|---|---|---|---|"]
    for name, _ in systems:
        m = metrics[name]["overall"]
        lines.append("| %s | %s | %s/%d |" % (name, " | ".join(fmt(m[k]) for k in METRICS),
                                               metrics[name]["sentences_exactly_right"], len(items)))
    lines += ["", "Counts (TP / FP / FN, errors corrected, correct tokens changed):", ""]
    for name, _ in systems:
        m = metrics[name]["overall"]
        lines.append("- %s: TP %d, FP %d, FN %d; %d of %d errors corrected; %d of %d correct tokens changed"
                     % (name, m["tp"], m["fp"], m["fn"], m["corrected_ok"], m["errors"],
                        m["false_corrections"], m["correct_tokens"]))
    lines += ["", "## By category", ""]
    for name, _ in systems:
        lines += ["### " + name, "",
                  "| Category | Errors | Detected | Corrected | False alarms | False corrections |", "|---|---|---|---|---|---|"]
        for cat, m in metrics[name]["by_category"].items():
            lines.append("| %s | %d | %d | %d | %d | %d |" % (cat, m["errors"], m["tp"], m["corrected_ok"],
                                                             m["fp"], m["false_corrections"]))
        lines.append("")
    lines += ["## Sentences the proposed system did not get exactly right", ""]
    for r in rows:
        if r["system"] == systems[-1][0] and not r["exact_match"]:
            lines += ["- **%s** (%s)  " % (r["id"], r["category"]), "  original: %s  " % r["original"],
                      "  expected: %s  " % r["expected"], "  output:   %s  " % r["output"],
                      "  flagged:  %s" % (r["flagged"] or "nothing")]
    with open(os.path.join(RESULTS, "task_a_report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
