"""Draw the report figures: workflow diagram and Task A metric comparison.

Usage:  python evaluation/make_figures.py      (after evaluate_task_a.py)
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "report", "figures")
os.makedirs(OUT, exist_ok=True)

INK, LINE, BLUE, AMBER, GREEN, GREY = "#1c2330", "#5d6778", "#dbe7ff", "#fff0cc", "#dff3e4", "#eef0f4"


def box(ax, x, y, w, h, title, body, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=color, ec=LINE, lw=1.1))
    ax.text(x + w / 2, y + h - 0.2, title, ha="center", va="top", fontsize=10, fontweight="bold", color=INK)
    ax.text(x + w / 2, y + h - 0.56, body, ha="center", va="top", fontsize=8, color=INK, linespacing=1.35)


def arrow(ax, p, q, label=None, style="-|>", rad=0.0, dashed=False, lx=0.0, ly=0.12):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=13, lw=1.2, color=LINE,
                                 connectionstyle="arc3,rad=%s" % rad, linestyle="--" if dashed else "-"))
    if label:
        ax.text((p[0] + q[0]) / 2 + lx, (p[1] + q[1]) / 2 + ly, label, ha="center", va="bottom",
                fontsize=7.5, color=LINE, style="italic")


def workflow():
    fig, ax = plt.subplots(figsize=(13, 8.2))
    ax.set_xlim(0, 13); ax.set_ylim(0, 8.8); ax.axis("off")
    W, H = 2.75, 1.75
    xs = [0.3, 3.5, 6.7, 9.9]
    top, mid, bot = 6.1, 3.3, 0.5
    box(ax, xs[0], top, W, H, "1. Text preprocessing", "tokenise with offsets\nsplit into sentences\nprotect URLs, numbers", GREY)
    box(ax, xs[1], top, W, H, "2. Error detection", "non-word: not in lexicon\nreal-word: confusable word\nscored against its context\nnames / terms / acronyms kept", BLUE)
    box(ax, xs[2], top, W, H, "3. Candidate generation", "edit distance 1-2\n(insert, delete, substitute,\ntranspose)\nMetaphone key, confusion sets", BLUE)
    box(ax, xs[3], top, W, H, "4. Contextual ranking", "final = 0.40 spelling + 0.10 sound\n+ 0.10 frequency + 0.40 context\ncontext = masked-LM probability\noriginal word competes too", BLUE)
    box(ax, xs[3], mid, W, H, "5. Uncertainty assessment", "score and lead thresholds\nabsolute LM probability\nhidden misspelled neighbours\n-> apply / suggest / keep", AMBER)
    box(ax, xs[2], mid, W, H, "6. Evidence record", "every candidate, score,\nedit operation, threshold\nand occlusion result\nstored with the decision", AMBER)
    box(ax, xs[1], mid, W, H, "7. Explanation generation", "built only from the record:\nwhy flagged, evidence,\nlead breakdown, counterfactual,\nstated uncertainty", GREEN)
    box(ax, xs[0], mid, W, H, "8. Faithfulness check", "re-rank without context,\nremove features, hide cited\nwords; withhold claims\nthat fail", GREEN)
    box(ax, xs[0], bot, W, H, "9. User interface", "highlight, ranked candidates,\nscores, explanation;\naccept / reject / alternative /\nadd to dictionary", GREY)
    box(ax, xs[1], bot, W, H, "10. Feedback store", "decisions and explanation\nratings logged per\n(word, context, suggestion)", GREY)
    box(ax, xs[2], bot, W + 3.2, H, "11. Learning from feedback",
        "user dictionary updated immediately\naccept / reject rates per (word, suggestion) adjust thresholds\n"
        "ranking weights re-fitted periodically\nrejected explanations reviewed, templates revised", GREY)
    y = top + H / 2
    for i in range(3):
        arrow(ax, (xs[i] + W, y), (xs[i + 1], y))
    arrow(ax, (xs[3] + W / 2, top), (xs[3] + W / 2, mid + H))
    y = mid + H / 2
    for i in (3, 2, 1):
        arrow(ax, (xs[i], y), (xs[i - 1] + W, y))
    arrow(ax, (xs[0] + W / 2, mid), (xs[0] + W / 2, bot + H))
    y = bot + H / 2
    arrow(ax, (xs[0] + W, y), (xs[1], y))
    arrow(ax, (xs[1] + W, y), (xs[2], y))
    arrow(ax, (xs[3] + W / 2, bot + H), (xs[3] + W / 2, mid), dashed=True)
    ax.text(xs[3] + W / 2 + 0.12, (bot + H + mid) / 2, "dictionary -> step 2\nweights -> step 4\nthresholds -> step 5",
            ha="left", va="center", fontsize=7.5, color=LINE, style="italic")
    ax.text(6.5, 8.6, "Proposed explainable spell-checking architecture", ha="center", va="top",
            fontsize=13, fontweight="bold", color=INK)
    fig.savefig(os.path.join(OUT, "workflow.png"), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def metrics_chart():
    path = os.path.join(HERE, "results", "task_a_metrics.json")
    if not os.path.exists(path):
        return
    data = json.load(open(path))
    keys = [("precision", "Detection\nprecision"), ("recall", "Detection\nrecall"), ("f1", "Detection\nF1"),
            ("correction_accuracy", "Correction\naccuracy"), ("false_correction_rate", "False correction\nrate")]
    colors = ["#9aa3b2", "#e0a23a", "#2456c8"]
    fig, ax = plt.subplots(figsize=(9.5, 4.2))
    n = len(data)
    for si, (name, m) in enumerate(data.items()):
        vals = [m["overall"][k] or 0 for k, _ in keys]
        xs = [i + (si - (n - 1) / 2) * 0.27 for i in range(len(keys))]
        bars = ax.bar(xs, vals, width=0.25, color=colors[si], label=name)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.015, ("%.3f" % v) if v < 0.1 else ("%.2f" % v),
                    ha="center", va="bottom", fontsize=7.5, color=INK)
    ax.set_xticks(range(len(keys))); ax.set_xticklabels([l for _, l in keys], fontsize=9)
    ax.set_ylim(0, 1.12); ax.set_ylabel("score")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.yaxis.grid(True, color="#e3e6ec", lw=0.8); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, 1.2), ncol=3)
    fig.savefig(os.path.join(OUT, "task_a_metrics.png"), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    workflow()
    metrics_chart()
    print("figures written to", OUT)
