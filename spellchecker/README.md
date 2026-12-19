# Intelligent Spell Checker with Explainable Correction Mechanism

NLP Applications, Assignment 1, Problem Statement 3.

A Flask web application that detects non-word and real-word spelling errors,
generates and ranks correction candidates using spelling, pronunciation,
frequency and sentence context, keeps the original word when the evidence is
weak, and explains every recommendation from the evidence it actually used.

## 0. Quick start for the team: one file does everything

Each team member can run this from the `spellchecker` folder (Windows, macOS, Linux or the virtual lab):

```bash
python3 run_demo.py --name "Your Name" --id YOUR_STUDENT_ID --eval      # Windows: py run_demo.py ...
```

It sets up `venv/` and installs the requirements (first run only, needs internet, about 1.5 GB), prints the
operating system and Python version, re-runs both evaluations (`--eval`, about 2 minutes), starts the web
application, opens it in the browser and then leads you through the 12 screenshots one at a time: what to
type, what to click and the exact file name to save each one under in `report/screenshots/`.
Press Enter after saving each screenshot, `s` to skip one, `q` to stop. At the end it stops the application
and puts `data/` back as it was.

Useful options: `--port 5055` if port 5000 is busy, `--host 0.0.0.0` if the browser is on another machine,
`--no-browser`, `--out DIR` to save the screenshots elsewhere, `--auto` to take the browser screenshots
automatically (needs `pip install playwright` and `python -m playwright install chromium`), and `--report`
to rebuild `report/Technical_Report.docx` with your screenshots and the lab's details.

## 1. Run the application

Requires Python 3.9 or newer and about 1.5 GB of disk space (PyTorch + model).

```bash
python3 -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000>. On the first start the DistilBERT model
(`distilbert-base-uncased`, about 270 MB) is downloaded from the Hugging Face
Hub and cached. Start-up takes 10 to 20 seconds.

If the virtual lab is reached through a browser on another machine, start
with `python app.py --host 0.0.0.0 --port 5000` and open the lab's address.

No internet access to the Hugging Face Hub? The application then prints a
notice and falls back to the bundled bigram language model. To force a mode:

```bash
python app.py --context ngram      # bigram model only, no download, no PyTorch needed
python app.py --context mlm        # masked language model, fail if it cannot be loaded
```

A model copied by hand can be used with
`SPELL_MLM_MODEL=/path/to/model python app.py`.

CPU-only PyTorch is enough (and much smaller):
`pip install torch --index-url https://download.pytorch.org/whl/cpu`.

## 2. Using the interface

1. Type or paste text (several sentences are fine) and press **Check spelling**
   (or Ctrl+Enter). **Load example** fills in a demonstration text.
2. Highlighted words: red = non-word error, amber = real-word (context) error,
   grey dashed = uncertain, original kept. Names and terms that were recognised
   and left alone have a green dotted underline; hover to see why.
3. Click a highlighted word. The right panel shows every candidate with its
   spelling, sound, frequency, context and final ranking score.
   **Accept**, **Reject**, or **Use** another candidate. **Add to dictionary**
   stores the word in `data/user_dictionary.txt` so it is never flagged again.
4. The explanation has two views: *Spelling + context* (Strategy 2) and
   *Spelling only* (Strategy 1).
5. Original and corrected text are shown side by side and printed in the
   terminal. **Confirm final text** prints the final text and your decisions in
   the terminal and appends them to `data/feedback.jsonl`.

## 3. Reproduce the experiments

```bash
python evaluation/evaluate_task_a.py     # baseline vs proposed, Task A dataset
python evaluation/evaluate_task_b.py     # explanations, perturbation, failure cases
python evaluation/make_figures.py        # workflow diagram and metrics chart
```

Results are written to `evaluation/results/`:

| File | Content |
|---|---|
| `task_a_report.md`, `task_a_metrics.json`, `task_a_predictions.csv` | Task A comparison, per-category counts, every prediction |
| `task_b_evidence.csv` | every candidate of every flagged word with lexical, contextual and final scores |
| `task_b_decisions.csv` | one row per flagged word with both generated explanations |
| `task_b_explanations.md` | the explanations in readable form |
| `task_b_strategy_metrics.json`, `task_b_report.md` | Strategy 1 vs Strategy 2 on the explanation criteria |
| `task_b_perturbation.md`, `.json` | contextual perturbation experiment |
| `task_b_failure_cases.md` | evidence and explanations for the failure cases |
| `products_languagetool.txt`, `products_hunspell.txt`, `products_aspell.txt` | raw output of three existing tools on the common subset (see `evaluation/products/`) |

## 4. Project layout

```
run_demo.py                  one-file set-up, run and screenshot guide for the team (section 0)
run.sh                       set-up and start in one step (Linux/macOS)
app.py                       Flask backend (routes, terminal output, feedback log)
templates/index.html         web page
static/app.js, style.css     front end (plain JavaScript, no external libraries)
spellcheck/
  lexical.py                 Damerau-Levenshtein distance with edit operations, Metaphone
  resources.py               lexicon, bigram counts, domain terms, confusion sets
  candidates.py              candidate generation
  context.py                 masked-language-model scorer and bigram scorer
  engine.py                  detection, ranking, decision (IntelligentSpellChecker)
  baseline.py                conventional dictionary + edit-distance baseline
  explain.py                 explanation generation (Strategy 1 and Strategy 2)
data/                        lexicon, bigrams, domain_terms.txt, confusion_sets.json, user dictionary
evaluation/                  datasets, metric definitions, experiment scripts, results
report/                      Technical_Report.docx, figures, screenshots, build_report.py (needs python-docx)
```

Ranking weights and decision thresholds are in `DEFAULT_CONFIG` at the top of
`spellcheck/engine.py`. Domain terms can be added to `data/domain_terms.txt`.

## 5. Datasets

| File | Purpose |
|---|---|
| `evaluation/dev_set.json` | 32 sentences used only to choose weights and thresholds |
| `evaluation/dataset_task_a.json` | 36 labelled sentences, 6 categories (Task A) |
| `evaluation/dataset_task_b.json` | 21 labelled sentences, 7 categories (Task B) |
| `evaluation/perturbation_pairs.json` | 7 sentence pairs, same target word, different context |
| `evaluation/challenging_cases.json` | failure and challenging cases analysed in the report |

All sentences were written for this assignment.

## 6. External resources

| Resource | Use | Source / licence |
|---|---|---|
| `frequency_dictionary_en_82_765.txt` | lexicon and unigram counts (82,765 words) | SymSpell project (Wolf Garbe), MIT; built from Google Books Ngram data and SCOWL |
| `frequency_bigramdictionary_en_243_342.txt` | bigram counts for the fallback context model | SymSpell project, MIT |
| `distilbert-base-uncased` | masked language model for contextual scores | Sanh et al. 2019, Hugging Face Hub, Apache 2.0 |
| Flask | web backend | BSD-3 |
| PyTorch, Transformers | running the language model | BSD-3, Apache 2.0 |
| jellyfish | Metaphone pronunciation keys | MIT |
| matplotlib | report figures | PSF-style |

Only the two data files of SymSpell are used; its spell-checking code is not.
Candidate generation, ranking, the decision rule and the explanations are
implemented in this project.
