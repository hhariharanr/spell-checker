"""Build report/Technical_Report.docx from the experiment results.

Usage:  pip install python-docx ; python report/build_report.py
Tables are filled from evaluation/results/*.json, so re-run the experiments first.
"""
import json
import os

from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.shared import Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "evaluation", "results")
A = json.load(open(os.path.join(RES, "task_a_metrics.json")))
B = json.load(open(os.path.join(RES, "task_b_strategy_metrics.json")))
PERT = json.load(open(os.path.join(RES, "task_b_perturbation.json")))
DATA_A = json.load(open(os.path.join(ROOT, "evaluation", "dataset_task_a.json")))
DATA_B = json.load(open(os.path.join(ROOT, "evaluation", "dataset_task_b.json")))
# written by run_demo.py when the application is run in the virtual lab
LAB_FILE = os.path.join(HERE, "lab_environment.json")
LAB = json.load(open(LAB_FILE)) if os.path.exists(LAB_FILE) else None

TEAM = [  # name, student ID (BITS Pilani WILP)
    ("Lakshit Sharma", "2025AA05485"),
    ("Hariharan R", "2025AA05695"),
    ("Harsh Deep Singh", "2025AB05204"),
    ("Harshit Anand", "2025AA05676"),
]

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(10.5)
for s in doc.sections:
    s.left_margin = s.right_margin = Inches(0.9)
    s.top_margin = s.bottom_margin = Inches(0.8)


def h(text, level=1):
    doc.add_heading(text, level)


def p(text, bold=False, italic=False):
    para = doc.add_paragraph()
    run = para.add_run(text)
    run.bold, run.italic = bold, italic
    return para


def todo(text):
    para = doc.add_paragraph()
    run = para.add_run("TO COMPLETE: " + text)
    run.font.highlight_color = WD_COLOR_INDEX.YELLOW
    run.bold = True


def bullets(items):
    for it in items:
        doc.add_paragraph(it, style="List Bullet")


def table(header, rows, widths=None, size=9):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Light Grid Accent 1"
    for i, c in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ""
        r = cell.paragraphs[0].add_run(str(c))
        r.bold = True
        r.font.size = Pt(size)
    for row in rows:
        cells = t.add_row().cells
        for i, c in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(c))
            r.font.size = Pt(size)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph()
    return t


def image(name, width=6.6, caption=None):
    path = os.path.join(HERE, name)
    if os.path.exists(path):
        doc.add_picture(path, width=Inches(width))
        if caption:
            c = doc.add_paragraph()
            r = c.add_run(caption)
            r.italic = True
            r.font.size = Pt(9)
            r.font.color.rgb = RGBColor(0x55, 0x5E, 0x6E)


def f(x):
    return "n/a" if x is None else "%.3f" % x


names = list(A.keys())
BASE, NGRAM, MLM = names[0], names[1], names[2]
ob, on, om = A[BASE]["overall"], A[NGRAM]["overall"], A[MLM]["overall"]
s1, s2 = B["strategy_1_lexical"], B["strategy_2_combined"]
cal = B["C6_calibration"]
mb = B["spell_checking_on_task_b"]


def frac(r):
    return "%d/%d" % (r["passed"], r["of"])


# =============================================================== title
doc.add_heading("Intelligent Spell Checker with Explainable Correction Mechanism", 0)
p("NLP Applications, Assignment 1, Problem Statement 3: Technical Report")
p("Team members", bold=True)
table(["Name", "Student ID", "Contribution"], [[n, i, ""] for n, i in TEAM], widths=[2.4, 1.6, 2.8])
todo("group number (if the course assigns one), submission date, and each member's contribution, "
     "or delete the Contribution column if the course does not ask for it.")

h("1. Summary")
p("This report describes a web-based spell checker that detects non-word errors and real-word (context) errors, "
  "generates correction candidates, ranks them with a combination of spelling and context evidence, keeps the "
  "original word when the evidence is weak, and explains each recommendation from the numbers it actually used.")
bullets([
    "Task A. On a labelled set of %d sentences (%d word tokens, %d errors) the proposed system reaches detection "
    "F1 %.3f and correction accuracy %.3f with a false correction rate of %.3f. The conventional dictionary and "
    "edit-distance baseline reaches F1 %.3f, correction accuracy %.3f and false correction rate %.3f."
    % (len(DATA_A["items"]), om["errors"] + om["correct_tokens"], om["errors"], om["f1"], om["correction_accuracy"],
       om["false_correction_rate"], ob["f1"], ob["correction_accuracy"], ob["false_correction_rate"]),
    "Task B. On %d flagged words from a second set of %d sentences, an explanation built from spelling evidence alone "
    "accounts for the system's decision in %s cases; an explanation built from spelling and context evidence "
    "accounts for it in %s. In all 7 contextual perturbation pairs the recommendation and the explanation changed "
    "with the context, and both outputs were correct." % (B["with_candidates"], len(DATA_B["items"]),
                                                          frac(s1["C1_decision_consistency"]), frac(s2["C1_decision_consistency"])),
    "Failures found. Two wrong corrections were applied automatically although the system's own explanation rated "
    "them low confidence; three real-word errors were missed without any message; one explanation contradicted "
    "itself. Section 3.5 analyses them and Section 4 proposes an architecture that addresses them.",
])

# =============================================================== Task A
h("2. Task A: design and development")
h("2.1 Implementation and execution in the virtual lab", 2)
p("The application is plain Python with a Flask backend and an HTML and JavaScript front end without external "
  "JavaScript libraries. Dependencies are listed in requirements.txt (Flask, PyTorch, Transformers, jellyfish). "
  "The steps to run it are:")
bullets(["python3 -m venv venv, then source venv/bin/activate",
         "pip install -r requirements.txt",
         "python app.py, then open http://127.0.0.1:5000",
         "python evaluation/evaluate_task_a.py and python evaluation/evaluate_task_b.py reproduce every number in this report"])
p("Language resources: an 82,840-entry English lexicon with corpus counts and 242,342 bigram counts from SymSpell "
  "(Garbe, n.d.; bundled in data/), "
  "a file of 110 domain terms and abbreviations, 74 confusion sets of commonly confused words, and the pretrained "
  "DistilBERT masked language model, which is downloaded on first start. If the model cannot be downloaded, the "
  "application falls back to the bundled bigram model and says so in the terminal.")
p("The project also contains run_demo.py, a single file that creates the environment, records the operating system "
  "and library versions, optionally re-runs both evaluations, starts the application and leads the user through "
  "every screenshot in this report: python run_demo.py --eval.")
if LAB:
    p("Virtual lab run: %s, Python %s, PyTorch %s, Transformers %s, %s CPU cores, contextual model %s (%s)."
      % (LAB["os_pretty"], LAB["python"], LAB["torch"], LAB["transformers"], LAB["cpu_count"],
         LAB.get("context_model", "not recorded"), LAB["date"][:10]))
else:
    todo("run python run_demo.py in the virtual lab; it records the lab's operating system and Python version in "
         "report/lab_environment.json, and this paragraph is then filled in when the report is rebuilt. The results "
         "in this draft were produced with Python 3.13, PyTorch 2.15 and Transformers 5.27 on a 4-core CPU.")
image("screenshots/00_terminal_app_started.png", 6.2, "Figure 1a. The application started in the virtual lab terminal.")

h("2.2 Web interface", 2)
table(["Requirement", "How it is met"], [
    ["HTML and JavaScript front end, Flask backend", "templates/index.html, static/app.js, app.py"],
    ["Text with multiple sentences", "Free-text box; the backend splits the text into sentences and checks each with its own context"],
    ["Highlight errors, show candidates", "Red: non-word error. Amber: real-word error. Grey dashed: uncertain, original kept. Clicking a word lists up to 12 candidates"],
    ["Accept, reject, select an alternative", "Accept and Reject buttons, a Use button on every candidate, and Add to dictionary"],
    ["Original and corrected text on page and terminal", "Two panels on the page; the backend prints both for every check and again when the user confirms the final text"],
    ["Ranking scores", "Each candidate row shows the spelling, sound, frequency and context scores and the final ranking score; a summary table lists all words"],
], widths=[2.2, 4.6])
image("screenshots/03_realword_explanation.png", 6.2, "Figure 1. Results page: highlighted errors, ranked candidates with scores, explanation, original and corrected text.")
image("screenshots/11_terminal_output.png", 6.2, "Figure 1b. Original and corrected text, and the final text after the user's decisions, printed in the terminal.")
SHOT_FILES = ["00_terminal_app_started.png", "01_input.png", "02_results.png", "03_realword_explanation.png",
              "04_lexical_only_explanation.png", "05_accept_reject_alternative.png", "06_final_text.png",
              "07_same_word_two_contexts.png", "08_uncertain_original_kept.png",
              "09_failure_case_wrong_correction.png", "10_names_and_terms_kept.png", "11_terminal_output.png"]
missing_shots = [n for n in SHOT_FILES if not os.path.exists(os.path.join(HERE, "screenshots", n))]
if missing_shots:
    todo("screenshots still missing from report/screenshots/: %s. Run python run_demo.py in the virtual lab and "
         "save each screenshot under the name it gives, then rebuild this report." % ", ".join(missing_shots))

h("2.3 Spell-checking method", 2)
p("Detection.", bold=True)
bullets([
    "Non-word errors: a word is unknown when it is not in the lexicon and not in the domain or user dictionary.",
    "Protected words: words written in capitals (acronyms), words with an inner capital (product names such as PyTorch), "
    "words in the domain file, and tokens containing digits, URLs or e-mail addresses are never changed. A capitalised "
    "unknown word is treated as a probable name: it is changed only if a candidate one edit away reaches a final score "
    "of 0.75 instead of the usual 0.45.",
    "Real-word errors: every valid word that has confusable alternatives (members of its confusion set, or frequent "
    "words one edit away) is scored together with those alternatives in its sentence. The word as typed is itself a "
    "candidate; the word is flagged only when an alternative beats it.",
])
p("Candidate generation.", bold=True)
bullets([
    "Edit distance: all lexicon words within one edit, and within two edits for words of four or more letters. The "
    "edits are insertion, deletion, substitution and transposition (restricted Damerau-Levenshtein distance), so all "
    "four error types required by the assignment are covered by construction.",
    "Phonetic similarity: lexicon words with the same Metaphone key (Philips, 1990) and at most four edits away, which recovers "
    "sound-based misspellings that are far in edit distance.",
    "Confusion sets: 74 hand-listed sets of homophones and commonly confused words (their/there/they're, affect/effect).",
])
p("Ranking. One formula is used for non-word and real-word errors:", bold=True)
p("It combines evidence about how the word was mistyped with evidence about which word fits the sentence, as in the "
  "noisy channel approach (Kernighan et al., 1990; Jurafsky & Martin, 2026, Appendix D). Real-word errors can only "
  "be found from the context (Mays et al., 1991), which is why the context feature carries the same weight as spelling.")
p("final = 0.40 x lexical + 0.10 x phonetic + 0.10 x frequency + 0.40 x context", italic=True)
table(["Feature", "Definition", "Why it is included"], [
    ["lexical", "1 - Damerau-Levenshtein distance / length of the longer word", "Most typing errors are one edit from the intended word (Damerau, 1964)"],
    ["phonetic", "1 if the Metaphone keys are equal, 0.5 if they are one edit apart, else 0", "Separates candidates at the same edit distance when the writer spelled by sound"],
    ["frequency", "log10 of the corpus count, scaled to 0 to 1", "Prior: common words are intended more often than rare ones"],
    ["context", "DistilBERT log-probability of the candidate at the masked position, turned into a share over the competing candidates by a softmax with temperature 3", "Only source of evidence for real-word errors and for candidates tied on spelling"],
], widths=[0.9, 3.1, 2.8])
p("Decision. A non-word is corrected automatically when the best candidate scores at least 0.45 and leads the "
  "runner-up by at least 0.04. A valid word is replaced only when the alternative leads the word as typed by 0.10 "
  "in final score and the language model prefers it by a factor of at least 20 (log-odds 3.0). In every other "
  "case the original word is retained: it is shown as uncertain with its candidates, or, if no candidate exists, "
  "as an unknown word that was kept. Neighbouring misspelled words are hidden from the language model while a word "
  "is scored, so one error does not distort the context of another.", bold=False)
p("Justification of techniques and parameters.", bold=True)
bullets([
    "Masked language model rather than n-grams as the main context model: it conditions on words on both sides and at "
    "a distance. The bigram model only sees the two adjacent words. Both were evaluated (Section 2.4); the bigram "
    "variant has lower precision and corrects fewer errors.",
    "DistilBERT (Sanh et al., 2019), a distilled version of BERT (Devlin et al., 2019), rather than a larger model: 66 million parameters, runs on a CPU in about 0.26 s per sentence on the "
    "Task A set (the baseline takes about 0.01 s).",
    "A linear weighted score rather than a learned ranker: each feature's share of the final score can be read off "
    "directly, which the explanation component depends on (Section 3.2).",
    "Weights, temperature and thresholds were chosen by a grid search on a separate development set of 32 sentences "
    "(evaluation/dev_set.json) that shares no sentence with the evaluation sets. The chosen setting gave 24 of 26 "
    "errors corrected and no false correction on the development set. Without the temperature, the context share "
    "was close to 0 or 1 and overruled spelling evidence: 'recieve' was corrected to 'received' or 'retrieve'.",
    "Edit distance two is not searched for words shorter than four letters, because nearly every short word is two "
    "edits from another short word.",
    "Inflection pairs (walk/walks, play/played) are excluded from real-word alternatives: they are grammar errors, "
    "and including them produced false alarms on correct text.",
])

h("2.4 Integration and performance evaluation", 2)
p("Dataset. evaluation/dataset_task_a.json contains %d sentences written for this assignment, six in each category: "
  "non-word errors, real-word contextual errors, sentences with multiple errors, ambiguous candidates, proper nouns "
  "and domain terminology, and correct sentences. Each item stores the original sentence, the expected sentence and "
  "the category. It contains %d word tokens, of which %d are errors."
  % (len(DATA_A["items"]), om["errors"] + om["correct_tokens"], om["errors"]))
p("Baseline. The conventional approach of Norvig (2007, updated 2016): a word is an error only if it is not in the dictionary; "
  "candidates are dictionary words at edit distance 1, else 2; the most frequent closest candidate is always applied. "
  "It uses the same lexicon as the proposed system.")
p("Metrics, computed per word token:", bold=True)
bullets([
    "A token is an error if it differs from the expected token. It is flagged if the system highlights it (confident or uncertain).",
    "TP = error and flagged; FP = not an error but flagged; FN = error and not flagged.",
    "Detection precision = TP / (TP + FP); recall = TP / (TP + FN); F1 = 2PR / (P + R).",
    "Correction accuracy = errors whose output token equals the expected correction / all errors. An error that is "
    "flagged as uncertain and left unchanged counts as detected but not corrected.",
    "False correction rate = correct tokens that the system changed / all correct tokens.",
])
table(["System", "Precision", "Recall", "F1", "Correction accuracy", "False correction rate", "Sentences exactly right"],
      [[n, f(A[n]["overall"]["precision"]), f(A[n]["overall"]["recall"]), f(A[n]["overall"]["f1"]),
        f(A[n]["overall"]["correction_accuracy"]), f(A[n]["overall"]["false_correction_rate"]),
        "%d/%d" % (A[n]["sentences_exactly_right"], len(DATA_A["items"]))] for n in names],
      widths=[2.3, 0.7, 0.7, 0.6, 0.9, 0.9, 0.8])
table(["System", "TP", "FP", "FN", "Errors corrected", "Correct tokens changed"],
      [[n, A[n]["overall"]["tp"], A[n]["overall"]["fp"], A[n]["overall"]["fn"],
        "%d of %d" % (A[n]["overall"]["corrected_ok"], A[n]["overall"]["errors"]),
        "%d of %d" % (A[n]["overall"]["false_corrections"], A[n]["overall"]["correct_tokens"])] for n in names])
image("figures/task_a_metrics.png", 6.2, "Figure 2. Task A metrics. For the false correction rate, lower is better.")
p("Errors corrected per category (errors in the category in brackets):", bold=True)
cats = list(A[MLM]["by_category"].keys())
table(["Category"] + ["Baseline", "Proposed, bigram", "Proposed, DistilBERT"],
      [[c + " (%d)" % A[MLM]["by_category"][c]["errors"]] +
       ["%d corrected, %d false alarms, %d false corrections" % (A[n]["by_category"][c]["corrected_ok"], A[n]["by_category"][c]["fp"],
                                                                 A[n]["by_category"][c]["false_corrections"]) for n in names] for c in cats],
      widths=[1.4, 1.8, 1.8, 1.8])
p("Reading the results. The baseline corrects all six single non-word errors but none of the six real-word errors, "
  "and it alters names and domain terms: %d false alarms and %d false corrections in the proper-noun and "
  "domain category, against none for the proposed system. On the ambiguous category the baseline corrects no "
  "error, because it always takes the most frequent closest word. The dataset is small, so differences of one "
  "or two tokens should not be over-read."
  % (A[BASE]["by_category"]["proper-domain"]["fp"], A[BASE]["by_category"]["proper-domain"]["false_corrections"]))

h("2.5 Failure cases of the proposed system (Task A)", 2)
table(["Case", "Output", "Type", "Cause"], [
    ["A09: The dog wagged its tale when we came home.", "wagged changed to tagged; tale correctly changed to tail",
     "Unnecessary correction",
     "Real-word errors are checked one at a time. While 'wagged' was scored, the uncorrected 'tale' was still in the "
     "sentence, and the language model's top guesses for the slot were 'told' and 'tells'. Neither 'wagged' nor "
     "'tagged' was plausible in absolute terms, but 'tagged' was about 230 times more likely than 'wagged', which "
     "passed the relative test."],
    ["A14: We recieved the invoce and payed it the same day.", "payed changed to played; invoce kept (suggestion: income)",
     "Incorrect prediction",
     "'payed' is a valid, rare lexicon entry, so it is treated as a real word. 'paid' is two edits away and not in "
     "a confusion set, so it was never a candidate; 'played' was the only one. For 'invoce', the language model gave "
     "'invoice' almost no probability in this sentence and preferred 'income' (51% of the context share), with "
     "'payed' as a supporting word; the lead of 'income' was 0.038, below 0.04, so the word was kept."],
    ["A10: ... swam in the see.", "see kept, flagged uncertain (suggestion: sea)", "Missed correction",
     "The model prefers 'sea' by a factor of about 930, but 13 candidates share the context score and the temperature "
     "flattens it, so the final-score lead was 0.020 against the required 0.10."],
    ["A19: He hit the bal over the fence.", "bal kept, flagged uncertain (suggestion: ball)", "Missed correction",
     "'bal' is an entry in the lexicon, so it was handled as a real word and had to beat itself by 0.10; the lead of "
     "'ball' was 0.024. The lexicon contains rare entries that are more often typos than intended words."],
    ["A16, A17: befor, studing", "kept, flagged uncertain (correct word ranked first)", "Missed correction",
     "Two other misspelled words in each sentence were hidden from the model, which left little context. 'before' led "
     "'for' by 0.017 and 'studying' led 'standing' by 0.013, both below 0.04."],
], widths=[1.6, 1.4, 0.9, 2.9], size=8.5)

# =============================================================== Task B
h("3. Task B: explainable spell checking")
h("3.1 Dataset and recorded evidence", 2)
p("evaluation/dataset_task_b.json contains %d sentences, three in each of seven categories: single obvious "
  "correction, multiple plausible candidates, correct word in an inappropriate context, phonetically similar words, "
  "domain terms and proper nouns, sentences where the correction cannot be determined, and correct sentences. "
  "Running it through the Task A application gave precision %.3f, recall %.3f, F1 %.3f, correction accuracy %.3f "
  "and false correction rate %.3f. No word was flagged in the domain and correct categories."
  % (len(DATA_B["items"]), mb["precision"], mb["recall"], mb["f1"], mb["correction_accuracy"], mb["false_correction_rate"]))
p("For every flagged word the script records the original word and sentence, every candidate, its edit distance, "
  "lexical similarity, phonetic similarity, frequency score, language-model log-probability, contextual relevance "
  "score, final ranking score, the recommendation and the expected correction (task_b_evidence.csv, one row per "
  "candidate). The decisions are summarised below.")
table(["ID", "Word", "Type", "Decision", "Top candidate", "Expected", "Stated confidence", "Spelling evidence alone picks the same word"],
      [[a["id"], a["word"], a["type"], a["status"], a["recommended"], " / ".join(dict.fromkeys(a["gold"])),
        a.get("confidence"), "yes" if a.get("c1_lexical") else "no"] for a in B["per_issue"]], size=8.5)
p("Two phonetic items (B11 right for write, B12 isle for aisle) were not flagged at all; see Section 3.5.")

h("3.2 Explanation-generation component", 2)
p("spellcheck/explain.py builds each explanation only from the evidence record that the engine stored while deciding: "
  "candidate scores, edit operations, pronunciation keys, language-model probabilities, thresholds and the result of "
  "an occlusion test. It performs no new lookup and uses no generative model. The occlusion test hides each context "
  "word in turn and measures how much the language model's preference for the recommended word over its rival drops; "
  "the words with the largest drop are reported as the supporting context.")
table(["Question in the assignment", "Where the explanation answers it"], [
    ["Why was the word identified as an error?", "'Why flagged': not in the lexicon, or a valid word that the language model finds N times less likely than an alternative"],
    ["What evidence supports the correction?", "'Spelling evidence' (edit operations, similarity, pronunciation key) and 'Context evidence' (share of context probability, supporting context words)"],
    ["Why this candidate over the others?", "'Why X rather than Y': both final scores and the lead split by feature"],
    ["What factors contributed to the ranking?", "'Ranking formula' with the weights, and the per-feature split of the lead"],
    ["When is the system uncertain?", "'Uncertainty': lead below the threshold, lead below twice the threshold, misspelled neighbours hidden, no supporting context word, or a low absolute language-model probability"],
], widths=[2.3, 4.5])
p("Example, generated for 'bak' in 'She went to the bak to deposit her salary.' (Strategy 2):", bold=True)
bullets([
    "Why flagged: 'bak' was flagged because it is not in the lexicon.",
    "Spelling evidence: 'bank' is 1 edit away from 'bak' (the letter 'n' was left out), a spelling similarity of 0.75; the pronunciation keys are close.",
    "Context evidence: the masked language model gives 'bank' 64% of the probability shared by the 12 competing words ('back' gets 6%). The words that most favour 'bank' over 'back' are 'the', 'salary', 'to'.",
    "Why 'bank' rather than 'back': final score 0.684 against 0.506 (lead 0.178): spelling similarity +0.000, pronunciation -0.050, word frequency -0.007, fit with the sentence +0.235.",
    "Counterfactual: if the sentence context were ignored, 'back' would have ranked first.",
])

h("3.3 Comparison of the two explanation strategies", 2)
p("Strategy 1 explains the recommendation from spelling evidence only (edit operations, similarity, pronunciation, "
  "frequency). Strategy 2 adds the contextual evidence, the per-feature split, a counterfactual and the uncertainty "
  "statement. Both are generated for every flagged word. The criteria are computed by evaluate_task_b.py; none is "
  "a hand-assigned rating. The faithfulness criteria C4a to C4c follow the definition of Jacovi & Goldberg (2020): "
  "an explanation is faithful when it reflects the reasoning the system actually used. C4c is a form of the "
  "comprehensiveness test of DeYoung et al. (2020).")
table(["Criterion", "Definition", "Strategy 1", "Strategy 2"], [
    ["C1 Consistency with the decision", "The explanation accounts for what the system did. S1: the word that wins on spelling evidence alone is the recommended one. S2: names the system's recommendation and says the word was kept exactly when it was kept",
     frac(s1["C1_decision_consistency"]), frac(s2["C1_decision_consistency"])],
    ["C2 Tie resolution", "Among the %d hard cases (two best candidates within 0.02 on spelling evidence, or spelling evidence favouring another word): the explanation gives a reason that separates the recommended word" % B["hard_cases"],
     frac(s1["C2_tie_resolution"]), frac(s2["C2_tie_resolution"])],
    ["C3 Contextual relevance", "The explanation cites at least one context word, and every cited word occurs in the sentence",
     frac(s1["C3_contextual_relevance"]), frac(s2["C3_contextual_relevance"])],
    ["C4a Faithfulness: counterfactual", "The stated 'winner without context' equals the winner when the candidates are re-ranked with the context weight set to 0", "not applicable", frac(s2["C4a_counterfactual_claim"])],
    ["C4b Faithfulness: decisive feature", "The feature named as the largest part of the lead is the one whose removal shrinks the lead most", "not applicable", frac(s2["C4b_decisive_feature_claim"])],
    ["C4c Faithfulness: cited words", "Hiding all cited context words reduces the model's preference more than hiding the same number of other words, averaged over all choices", "not applicable", frac(s2["C4c_cited_words_beat_random"])],
    ["C5 Linguistic correctness", "Applying the stated edit operations to the typed word reproduces each candidate exactly",
     frac(B["C5_edit_operations_reproduce_candidate"]), frac(B["C5_edit_operations_reproduce_candidate"])],
], widths=[1.5, 3.5, 0.9, 0.9], size=8.5)
p("Findings. Strategy 1 accounts for the decision only where spelling evidence is enough: the three single-obvious "
  "items and three others. For all real-word errors it has to state that the word is correctly spelled and that "
  "spelling gives no reason to flag it. In the %d hard cases it never gives a separating reason, while Strategy 2 "
  "does in all of them, because the separating evidence is contextual. Strategy 2 is therefore both more informative "
  "and more accurate about the mechanism when candidates have similar lexical scores. C4a and C4b hold by "
  "construction, since the explanation reads the same numbers the ranker used; they are regression checks. C4c is "
  "the independent test. C5 was verified automatically; grammatical quality of the sentences was checked by reading "
  "all generated explanations (task_b_explanations.md)." % B["hard_cases"])
p("Calibration of the stated confidence (C6), over all %d flagged words with candidates in the Task A and Task B sets:"
  % (cal["wrong_recommendations"] + cal["right_recommendations"]))
table(["Stated confidence", "Top candidate right", "Top candidate wrong"],
      [[k, v["right"], v["wrong"]] for k, v in cal["by_confidence"].items()], widths=[2, 2, 2])
p("All %d wrong top candidates were labelled low confidence and none was labelled high. The label is conservative: "
  "only %d of %d right recommendations were stated with high confidence."
  % (cal["wrong_recommendations"], cal["right_with_high_confidence"], cal["right_recommendations"]))

h("3.4 Contextual perturbation experiment", 2)
p("Seven sentence pairs keep the same target word and change only the surrounding context "
  "(evaluation/perturbation_pairs.json). Scores are (lexical, context, final).")
rows = []
for e in PERT:
    a, b = e["contexts"]

    def cell(c):
        if not c["flagged"]:
            return "%s\nnot flagged; output %s (expected %s)" % (c["text"], c["output"], c["expected"])
        r = c["ranking"]
        return "%s\n%s -> %s (expected %s); %s (%.2f, %.2f, %.3f), next %s (%.2f, %.2f, %.3f)" % (
            c["text"], c["decision"], c["output"], c["expected"], r[0][0], r[0][1], r[0][2], r[0][3],
            r[1][0], r[1][1], r[1][2], r[1][3])
    rows.append([e["id"], e["target"], cell(a), cell(b), " / ".join(e["lexical_only_winner"]),
                 "yes" if e["both_correct"] else "no"])
table(["Pair", "Target", "Context A", "Context B", "Winner on spelling evidence alone (A / B)", "Both correct"], rows,
      widths=[0.4, 0.6, 2.4, 2.4, 0.6, 0.4], size=8)
p("In all seven pairs the recommendation changed with the context and both outputs were correct. The winner on "
  "spelling evidence alone was the same in both contexts of every pair, because the typed word is the same. A "
  "lexical explanation therefore cannot account for the change; the Strategy 2 explanations changed in the context "
  "share, the cited context words and the counterfactual. In P1 the cited words were 'the', 'salary' and 'to' for "
  "'bank' and 'came' and 'He' for 'back'; in P2 they were 'wrote' for 'pen' and 'fried', 'in' and 'eggs' for 'pan'. In P4 to P7 the valid word was not "
  "flagged in the context where it is correct. Full explanations for both contexts are in task_b_perturbation.md.")

h("3.5 Failure cases", 2)
p("(a) Incorrect correction with a convincing explanation.", bold=True)
p("'The dog wagged its tale' gave wagged -> tagged, and 'payed it the same day' gave payed -> played. Each explanation "
  "reads coherently: it names a one-letter edit, a large language-model factor ('about 232 times more likely', "
  "'over 1,000 times'), supporting context words and a per-feature split in which context is the largest part. "
  "Every number in it is correct. The conclusion is wrong because the factor is relative: in both cases the "
  "language model gave the recommended word an absolute probability below 0.002, and its own top guesses were other "
  "words ('told', 'tells'; 'received', 'signed'). A faithful explanation of a wrong decision is still persuasive.")
p("(b) Explanation that does not accurately reflect the ranking mechanism.", bold=True)
bullets([
    "Self-contradiction. For 'alot' in 'I think alot about the future' the explanation states that the largest part of "
    "the lead comes from fit with the sentence (+0.167) and, in the uncertainty line, that 'the choice rests mainly on "
    "spelling and word frequency'. The second sentence is produced by a rule that fires when no single context word "
    "passes the occlusion threshold; it does not look at the feature split. It is a template that sounds reasonable "
    "and is false for this case.",
    "Two different context numbers. For 'see' the explanation says the model finds 'sea' 'about 933 times more "
    "likely' and that 'sea' gets 45% of the context probability against 5%. Both are true, but the ranker uses the "
    "second, temperature-flattened number. A reader who sees the first will not understand why the word was kept.",
    "Occlusion artefacts. Function words are often cited as support ('the' for 'bank', 'and', 'it' for 'received'). "
    "The measurement is real (C4c passed in 12 of 12 cases), but a reader may take these as meaningful semantic cues.",
    "Silence. 'Please right your name' and 'walked down the isle' were not flagged, and nothing was shown. For 'right', "
    "'write' was a candidate with 82% of the context share but lost 0.587 to 0.603 because a two-edit candidate "
    "loses 0.16 on spelling. For 'isle', 'aisle' was never a candidate: its corpus count is below the 3,000,000 "
    "required of one-edit alternatives and the pair is not in a confusion set. 'Their going' was missed because "
    "'they're' is three word-pieces and the summed log-probability penalises it. The user sees none of this.",
])
p("(c) Correction recommended although the evidence is insufficient.", bold=True)
p("'The mn arrived late.' was corrected to 'men' (0.617 against 'man' 0.534) and 'He picked up the pn.' to 'pen' "
  "(0.542 against 'pin' 0.464). Neither sentence determines the word. In both, the language model's top guesses were "
  "unrelated words ('train', 'phone') and the absolute probability of the chosen word was below 0.004. The "
  "explanation said so and rated the confidence medium and low, yet the correction was applied, because the "
  "decision rule tests only the final score and the lead, not the conditions that set the confidence label. The "
  "third undetermined item, 'bech', was correctly kept as uncertain.")
p("What-if check. Withholding every low-confidence correction would have removed the only false correction on "
  "Task A, but would also have withheld 9 right corrections (30 of 36 corrected would become 21). A blanket gate "
  "is therefore too coarse; Section 4.2 proposes a narrower one. This check was made after the evaluation and is "
  "not part of the reported results.", italic=True)

# =============================================================== architecture
h("4. Proposed enhanced architecture")
image("figures/workflow.png", 6.7, "Figure 3. Workflow of the proposed architecture. Steps 1 to 4, 6, 7 and 9 exist in the submitted application; steps 5, 8, 10 and 11 are extended as described below.")
h("4.1 How the architecture addresses each challenge", 2)
table(["Challenge", "Design", "Supporting observation"], [
    ["Explaining why a correctly spelled word is contextually inappropriate",
     "Score the word as typed against its confusable alternatives in the sentence; report the probability ratio, the context words found by occlusion, and add part-of-speech evidence ('a determiner is expected before a noun; their is a determiner, there is not').",
     "Strategy 1 could not account for any real-word decision; Strategy 2 could for all of them (Section 3.3)."],
    ["Justifying one candidate among several at similar edit distance",
     "Per-feature split of the lead, plus the counterfactual 'without context the choice would be X'.",
     "10 of 13 flagged words were hard cases; spelling evidence separated none of them."],
    ["Contribution of embeddings, language models, n-grams, POS, morphology",
     "Masked language model: context probability and occlusion. N-grams: a countable, quotable statistic ('piece of' occurs N times, 'peace of' M times) as a second opinion. POS tags: a categorical reason and a check that the replacement keeps a grammatical sentence. Morphology: lemma-level candidates (payed -> pay + past tense -> paid) and explanations of inflection errors. Static embeddings: topical similarity between a candidate and the content words of the sentence (bank and salary).",
     "The payed -> played failure needs morphology; the bigram model alone reached F1 %.3f against %.3f, so it is a second opinion, not a replacement." % (on["f1"], om["f1"])],
    ["Telling a faithful explanation from a merely convincing one",
     "Step 8: every claim is machine-readable and re-computed before display (re-rank without the feature, hide the cited words). A claim that fails is withheld. Generated wording may only fill slots from the evidence record.",
     "C4a to C4c; the 'alot' contradiction would be caught by checking the uncertainty sentence against the feature split."],
    ["Communicating uncertainty",
     "Three outcomes instead of two: apply, suggest, keep. Show the lead, the threshold and the absolute language-model probability; when two candidates are close, show both with the context that would favour each.",
     "'bech' was kept with both 'beach' and 'bench' offered; 'mn' and 'pn' were not, which is the gap to close."],
    ["Explaining the decision to retain a word",
     "Every retained word gets a reason: protected by a named rule, no candidate, or best candidate below a stated threshold. Extend this to near-misses of the real-word stage ('write would fit better here but did not pass the threshold').",
     "Names already carry a reason on hover; 'right' and 'isle' were silent misses."],
    ["Preventing misleading explanations when the correction is wrong",
     "Make the decision depend on the same conditions as the confidence label: do not auto-apply a real-word replacement whose absolute probability is below a floor or which is absent from the model's own top guesses; re-check real-word flags after other corrections in the sentence are applied; always state that the context share is relative to the listed candidates.",
     "wagged -> tagged and payed -> played were applied with low stated confidence; a blanket low-confidence gate costs 9 right corrections, so the gate must be narrow."],
    ["Using feedback on rejected corrections and inaccurate explanations",
     "Log every accept, reject and alternative with the word, sentence and suggestion (already done in data/feedback.jsonl). Add to dictionary takes effect immediately. Per-pair rejection rates raise the threshold for that pair; accumulated decisions are used to re-fit the weights on held-out data; a 'this explanation is wrong' button routes the case to template review.",
     "The user dictionary and the feedback log are implemented; threshold adaptation and re-fitting are proposed, not implemented."],
], widths=[1.5, 3.2, 2.1], size=8.5)

h("4.2 Changes proposed to the current implementation", 2)
bullets([
    "Absolute-probability floor and top-guess test for automatic real-word replacement (addresses 3.5 a and c).",
    "Iterate the real-word stage: after a replacement, re-score the other flagged words in the sentence (addresses the wagged/tale interaction).",
    "Give confusion-set members the lexical score of a one-edit candidate, since homophones are confused regardless of edit distance (addresses right/write).",
    "Lemma-based candidates for irregular inflections and removal of rare lexicon entries that are usually typos (addresses payed, bal).",
    "Score multi-piece candidates by pseudo-log-likelihood of the whole sentence instead of summed piece probabilities (addresses they're).",
    "Report one context number, the one the ranker uses, and derive every uncertainty sentence from the feature split (addresses 3.5 b).",
    "Word splitting and merging candidates (alot -> a lot), which the current token-by-token design cannot produce.",
])
p("These are proposals. None has been implemented or measured, apart from the what-if check in Section 3.5.", italic=True)

h("4.3 Alternative approaches to generating explanations", 2)
table(["Approach", "Faithfulness", "Interpretability", "Contextual understanding", "Computation", "Usability"], [
    ["Rule-based linguistic ('i before e except after c')", "Low unless the rule is what the system applies; ours applies no such rules", "High", "None", "Negligible", "Good for learners, covers few errors"],
    ["Feature-based, from ranking scores (implemented)", "High by construction; verified by C4a, C4b", "Medium: needs the scores explained", "Only through the context score", "None beyond ranking", "Precise but numeric"],
    ["Generative language model writes the explanation", "Not guaranteed: fluent text can cite reasons that played no part", "High", "High", "A second large model per explanation", "Most readable, least verifiable"],
    ["Counterfactual (change the context, see the decision change)", "High: it is an experiment on the real system (C4c, Section 3.4)", "High: 'if the sentence said X, I would suggest Y'", "High", "One extra batch of model calls per flagged word", "Intuitive; needs care in choosing the changes"],
    ["Hybrid: feature-based core, counterfactual evidence, rule-based wording for known patterns (selected)", "High, with step 8 as a check", "High", "High", "As counterfactual", "Short reason first, numbers on demand"],
], widths=[1.6, 1.3, 1.0, 1.0, 1.0, 1.0], size=8.5)
p("Selected approach: the hybrid. The feature-based core is kept because it is the only approach whose statements "
  "are true by construction, and Section 3.3 shows it accounts for all 13 decisions. Counterfactual evidence is "
  "added because it is the part that an independent test supports (12 of 12) and because the perturbation "
  "experiment shows that context is what changes the decision. Rule-based wording is limited to patterns that can be "
  "recognised from the edit operations and confusion sets (a swapped 'ie', a homophone pair), where it makes the "
  "explanation shorter without adding a claim. A generative model is not used for content: failure case 3.5 (a) "
  "shows that even a fully faithful explanation persuades when the decision is wrong, and an unconstrained "
  "generator would add unverifiable claims on top. Cost: occlusion adds one batched model call per flagged word, "
  "within the 0.26 s per sentence measured on CPU.")

h("4.4 Existing products", 2)
p("Three existing tools were run on a common subset of eight sentences from the evaluation sets: LanguageTool 6.6 "
  "(the open-source writing-assistance engine, English US, built-in rules), Hunspell 1.7.2 with the en_US dictionary "
  "2020.12.07 (the spelling engine used by LibreOffice, Firefox and Chrome), and GNU Aspell 0.60.8.1. Commands and "
  "raw outputs are in evaluation/products/ and evaluation/results/products_*.txt.")
table(["Sentence", "LanguageTool 6.6", "Hunspell 1.7.2", "This project"], [
    ["B01 ... moved to tommorow afternoon.", "Flagged. 'Possible spelling mistake found.' 1 suggestion: tomorrow", "Flagged. tomorrow, morrow", "Corrected to tomorrow"],
    ["B04 She wrote the letter with a blue pn.", "Flagged. Same message. 127 suggestions, first: in, on, an, PA, PC, PM", "Flagged. 15 suggestions: on, pm, p, n, pen, pin, pan ...", "Corrected to pen; cites 'wrote'"],
    ["B16 He picked up the pn.", "Identical output to B04", "Identical output to B04", "Corrected to pen with low stated confidence (should have been kept)"],
    ["B08 We ate chocolate ice cream for desert.", "Flagged as a commonly confused word: 'Did you mean dessert (= a confectionery course that concludes a main meal) instead of desert (= a barren area of landscape with little precipitation)?'", "Not flagged", "Corrected to dessert; context share and supporting words given"],
    ["B19 The desert is very quiet at night.", "Not flagged", "Not flagged", "Not flagged"],
    ["B11 Please right your name at the top of the page.", "Not flagged", "Not flagged", "Not flagged"],
    ["A09 The dog wagged its tale when we came home.", "Not flagged", "Not flagged", "tale corrected to tail; wagged wrongly changed to tagged"],
    ["B14 Flipkart moved its microservices to Kubernetes last year.", "Not flagged", "3 words flagged: Flipkart (Flip kart, Flippant), microservices (micro services, microseisms), Kubernetes (Rubbernecks)", "Not flagged; names and terms kept"],
], widths=[1.6, 2.0, 1.6, 1.6], size=8.5)
p("Aspell behaved like Hunspell: the same words flagged and no real-word error detected. It returned 31 suggestions "
  "for 'tommorow' (first: tomorrow) and 100 for 'pn' (first: NP, Np, ON), and for 'Kubernetes' its first suggestion "
  "was 'Cabernet's'.")
table(["Question", "LanguageTool 6.6", "Hunspell / Aspell"], [
    ["Explains its recommendation?", "Non-word errors: a fixed message, 'Possible spelling mistake found', with no reason for the order of suggestions. Confused-word rule: a rule-based explanation with a definition of each word. It states what the words mean, not what in the sentence triggered the rule.", "No. A list of suggestions only."],
    ["Communicates uncertainty?", "Only through wording ('possible', 'possibly', 'did you mean'). No score or confidence, and the same wording for a clear case (tommorow) and an undecidable one (pn).", "No."],
    ["Distinguishes competing candidates?", "No. Candidates are an ordered list without scores. For 'pn' the list was identical in 'wrote the letter with a blue pn' and 'picked up the pn', so the context was not used to order non-word suggestions.", "No. Identical lists in both contexts."],
    ["Real-word errors", "1 of 3 detected (desert). 'right' for write and 'tale' for tail were missed; the correct use of desert was left alone.", "None detected, by design."],
    ["Names and domain terms", "Left unchanged.", "Three false alarms in one sentence."],
], widths=[1.6, 3.2, 2.0], size=8.5)
p("Comparison with this project. LanguageTool's confused-word message is more readable than the numeric explanation "
  "produced here and is a model for the rule-based wording proposed in Section 4.3. It is, however, tied to "
  "hand-written word pairs, gives no evidence from the sentence, and offers no signal of doubt. None of the three "
  "tools abstained on the undecidable 'pn' sentence or ranked its candidates by context.")
p("Not tested or unavailable. Only the open-source LanguageTool library with its built-in rules was run. Its optional "
  "n-gram data for confusion pairs and the premium and AI-based features of the hosted LanguageTool service were not "
  "available. Microsoft Word Editor, Google Docs and Grammarly need an account and a graphical session and could "
  "not be run in the development environment, so no claim is made about them. Hunspell and Aspell have no "
  "explanation or uncertainty feature to test.")
todo("optional: if your course expects a commercial product, enter the same eight sentences (evaluation/products/sents.tsv) "
     "into Word, Google Docs or Grammarly and add a column to the first table.")

h("4.5 Application scenarios and the effect of misleading explanations", 2)
bullets([
    "Language learning. A learner tends to trust the tool over their own judgement and learns from the explanation. "
    "An explanation such as the one for payed -> played ('over 1,000 times more likely in this sentence') would teach "
    "a wrong word with apparent statistical authority, and the learner would not learn 'paid'. For this audience "
    "the system should prefer suggest over apply and show the competing candidate with its context.",
    "Healthcare communication. Drug names and clinical terms are rare words close to common ones, and many are "
    "close to each other. The domain list protected the terms in the test sets, but a term missing from the list "
    "would be treated as a non-word; a confident explanation for replacing one drug name with another could "
    "change the meaning of an instruction. Unknown capitalised or term-like words should never be auto-corrected "
    "in this setting, and the explanation must say that the word is unknown to the system, not that it is wrong.",
    "Professional communication. A wrong automatic replacement that the writer does not notice (men for man, "
    "income for invoice) changes the content of a message sent under the writer's name. A persuasive explanation "
    "makes a quick accept more likely; showing the lead and the uncertainty line first reduces that risk.",
])

h("5. Limitations")
bullets([
    "The evaluation sets are small (36 and 21 sentences) and were written by the author of the system; they show "
    "behaviour on chosen categories, not accuracy on real user text.",
    "Thresholds were tuned on 32 development sentences and may not transfer to other text types.",
    "Only word-for-word errors are handled; split and merged words are not.",
    "The proper-noun rule relies on capitalisation, so a misspelled name is kept ('Londn') and lower-case names are flagged.",
    "The explanation criteria are automatic. No user study was run, so usefulness to readers is not measured.",
])

h("6. References")
p("APA style. Change the style if the course requires another one.", italic=True)
for ref in [
    "Damerau, F. J. (1964). A technique for computer detection and correction of spelling errors. Communications of the ACM, 7(3), 171-176.",
    "DeYoung, J., Jain, S., Rajani, N. F., Lehman, E., Xiong, C., Socher, R., & Wallace, B. C. (2020). ERASER: A benchmark to evaluate rationalized NLP models. In Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (pp. 4443-4458).",
    "Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. In Proceedings of NAACL-HLT 2019.",
    "Garbe, W. (n.d.). SymSpell [Software, MIT licence]. https://github.com/wolfgarbe/SymSpell. English frequency dictionary built from Google Books Ngram data (CC BY 3.0) and SCOWL (Spell Checker Oriented Word Lists); English bigram frequency dictionary.",
    "Jacovi, A., & Goldberg, Y. (2020). Towards faithfully interpretable NLP systems: How should we define and evaluate faithfulness? In Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics.",
    "Jurafsky, D., & Martin, J. H. (2026). Speech and language processing (3rd ed. draft), Appendix D: Spelling correction and the noisy channel. https://web.stanford.edu/~jurafsky/slp3/",
    "Kernighan, M. D., Church, K. W., & Gale, W. A. (1990). A spelling correction program based on a noisy channel model. In COLING 1990 Volume 2: Papers presented to the 13th International Conference on Computational Linguistics.",
    "Mays, E., Damerau, F. J., & Mercer, R. L. (1991). Context based spelling correction. Information Processing & Management, 27(5), 517-522.",
    "Norvig, P. (2007, updated 2016). How to write a spelling corrector. https://norvig.com/spell-correct.html",
    "Philips, L. (1990). Hanging on the Metaphone. Computer Language, 7(12).",
    "Sanh, V., Debut, L., Chaumond, J., & Wolf, T. (2019). DistilBERT, a distilled version of BERT: Smaller, faster, cheaper and lighter. arXiv:1910.01108. Model used: distilbert-base-uncased, Hugging Face Hub.",
]:
    doc.add_paragraph(ref, style="List Number")
p("Software and tools", bold=True)
bullets([
    "Flask, PyTorch, Hugging Face Transformers, jellyfish (Metaphone and Damerau-Levenshtein distance), matplotlib, python-docx.",
    "LanguageTool 6.6, open-source Java library, English (US) built-in rules. https://languagetool.org",
    "Hunspell 1.7.2 with the en_US dictionary 2020.12.07.",
    "GNU Aspell 0.60.8.1 with the English dictionary.",
])

h("Appendix: screenshots")
for name, cap in [
    ("screenshots/01_input.png", "A1. Text entry with several sentences."),
    ("screenshots/02_results.png", "A2. Detected issues, candidates and scores."),
    ("screenshots/04_lexical_only_explanation.png", "A3. Strategy 1 (spelling only) explanation for a real-word error."),
    ("screenshots/05_accept_reject_alternative.png", "A4. An alternative selected for one word and a recommendation rejected for another."),
    ("screenshots/06_final_text.png", "A5. Final text confirmed."),
    ("screenshots/07_same_word_two_contexts.png", "A6. Same misspelling, two contexts, two different corrections."),
    ("screenshots/08_uncertain_original_kept.png", "A7. Uncertain case: original word kept, candidates offered."),
    ("screenshots/09_failure_case_wrong_correction.png", "A8. Failure case: wagged changed to tagged, with low stated confidence."),
    ("screenshots/10_names_and_terms_kept.png", "A9. Names and domain terms left unchanged."),
    ("screenshots/12_evaluation_output.png", "A10. Evaluation summary reproduced in the virtual lab (python run_demo.py --eval)."),
]:
    image(name, 5.6, cap)

out = os.path.join(HERE, "Technical_Report.docx")
doc.save(out)
print("written", out)
