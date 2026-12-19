"""Flask backend of the intelligent spell checker.

Run:   python app.py            (then open http://127.0.0.1:5000)

Endpoints
    GET  /                 the web interface
    POST /api/check        {"text": ...} -> detected issues, candidates, scores, explanations
    POST /api/finalize     the user's accept / reject decisions -> final text (also logged as feedback)
    POST /api/dictionary   {"word": ...} -> add a word to the user dictionary
    GET  /api/feedback     summary of the stored feedback
"""
from __future__ import annotations

import argparse
import json
import os
import time

from flask import Flask, jsonify, render_template, request

from spellcheck import BaselineSpellChecker, IntelligentSpellChecker

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FEEDBACK_FILE = os.path.join(BASE_DIR, "data", "feedback.jsonl")

app = Flask(__name__)
checker = None      # created in main() so that importing this module stays cheap
baseline = None


def get_checker():
    global checker, baseline
    if checker is None:
        checker = IntelligentSpellChecker(context=os.environ.get("SPELL_CONTEXT", "auto"))
        baseline = BaselineSpellChecker(checker.res)
    return checker


def _slim(result: dict) -> dict:
    """Round the numbers and drop internals before sending JSON to the browser."""
    def r(x):
        return round(x, 4) if isinstance(x, float) else x

    issues = []
    for i in result["issues"]:
        cands = []
        for c in i["candidates"]:
            cands.append({
                "rank": c["rank"], "word": c["word"], "display": c["display"],
                "is_original": c["is_original"], "sources": c["sources"],
                "edit_distance": c["edit_distance"], "operations": c["operations_text"],
                "scores": {k: r(v) for k, v in c["scores"].items()},
                "contributions": {k: r(v) for k, v in c["contributions"].items()},
                "final": r(c["final"]),
            })
        issues.append({
            "id": i["id"], "start": i["start"], "end": i["end"], "word": i["word"],
            "type": i["type"], "status": i["status"], "recommended": i["recommended"],
            "candidates": cands,
            "explanations": {k: {"points": v["points"], "confidence": v.get("confidence")}
                             for k, v in i["explanations"].items()},
        })
    return {"original": result["original"], "corrected": result["corrected"],
            "issues": issues, "retained": result["retained"],
            "context_model": result["context_model"]}


def _print_terminal(title: str, original: str, corrected: str, issues=None) -> None:
    line = "=" * 72
    print("\n%s\n%s\n%s" % (line, title, line))
    print("ORIGINAL : %s" % original)
    print("CORRECTED: %s" % corrected)
    for i in issues or []:
        if not i["candidates"]:
            print("  - %-14s [%s, %s] no candidate; kept" % (i["word"], i["type"], i["status"]))
            continue
        ranked = ", ".join("%s=%.3f" % (c["word"], c["final"]) for c in i["candidates"][:4])
        action = "->" if i["status"] == "corrected" else "kept; suggestion"
        print("  - %-14s [%s, %s] %s %s   ranking: %s"
              % (i["word"], i["type"], i["status"], action, i["recommended"], ranked))
    print(line, flush=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/check", methods=["POST"])
def api_check():
    text = (request.get_json(silent=True) or {}).get("text", "")
    if not text.strip():
        return jsonify({"error": "Please enter some text."}), 400
    if len(text) > 5000:
        return jsonify({"error": "Please enter at most 5,000 characters."}), 400
    sc = get_checker()
    started = time.time()
    result = sc.check(text)
    base = baseline.check(text)
    _print_terminal("SPELL CHECK (automatic recommendations)", result["original"],
                    result["corrected"], result["issues"])
    out = _slim(result)
    out["baseline_corrected"] = base["corrected"]
    out["seconds"] = round(time.time() - started, 2)
    return jsonify(out)


@app.route("/api/finalize", methods=["POST"])
def api_finalize():
    data = request.get_json(silent=True) or {}
    original = data.get("original", "")
    final_text = data.get("final_text", "")
    decisions = data.get("decisions", [])
    _print_terminal("FINAL TEXT (after the user's decisions)", original, final_text)
    for d in decisions:
        print("  - %-14s %-9s recommended=%s chosen=%s"
              % (d.get("word"), d.get("action"), d.get("recommended"), d.get("chosen")))
    with open(FEEDBACK_FILE, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "original": original,
                             "final_text": final_text, "decisions": decisions}) + "\n")
    return jsonify({"ok": True, "stored": len(decisions)})


@app.route("/api/dictionary", methods=["POST"])
def api_dictionary():
    word = (request.get_json(silent=True) or {}).get("word", "").strip()
    if not word or len(word) > 60 or not all(ch.isalpha() or ch in "'-" for ch in word):
        return jsonify({"error": "Not a valid word."}), 400
    get_checker().res.add_user_term(word)
    print("[dictionary] '%s' added to data/user_dictionary.txt" % word, flush=True)
    return jsonify({"ok": True, "word": word})


@app.route("/api/feedback")
def api_feedback():
    counts = {}
    if os.path.exists(FEEDBACK_FILE):
        with open(FEEDBACK_FILE, encoding="utf-8") as fh:
            for line in fh:
                for d in json.loads(line).get("decisions", []):
                    key = "%s -> %s" % (d.get("word"), d.get("recommended"))
                    counts.setdefault(key, {"accepted": 0, "rejected": 0, "alternative": 0})
                    if d.get("action") in counts[key]:
                        counts[key][d["action"]] += 1
    return jsonify(counts)


def main():
    parser = argparse.ArgumentParser(description="Intelligent spell checker web application")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--context", choices=["auto", "mlm", "ngram"], default=None,
                        help="contextual model: masked language model, bigram model, or auto (default)")
    args = parser.parse_args()
    if args.context:
        os.environ["SPELL_CONTEXT"] = args.context
    print("Loading language resources and the contextual model ...", flush=True)
    sc = get_checker()
    print("Ready. Lexicon: %d words. Contextual model: %s" % (len(sc.res.counts), sc.scorer.description))
    print("Open http://%s:%d in a browser." % (args.host, args.port), flush=True)
    app.run(host=args.host, port=args.port, debug=False)


if __name__ == "__main__":
    main()
