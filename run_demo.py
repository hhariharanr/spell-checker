#!/usr/bin/env python3
"""One-file runner for the Intelligent Spell Checker (NLP Applications, Assignment 1, PS3).

Every team member can run this file on their own machine or in the virtual lab to
set up the project, start the web application and take the report's screenshots.

    python run_demo.py --name "Your Name" --id 2025aa00000

What it does, in order:
  1. Creates a virtual environment in ./venv and installs the requirements
     (CPU-only PyTorch, about 1.5 GB in total). Later runs skip this step.
  2. Prints the operating system, Python and library versions and saves them to
     report/lab_environment.json (the report's Section 2.1 is filled from it).
  3. Optionally (--eval) re-runs the Task A and Task B evaluations and redraws the figures.
  4. Starts the web application, opens it in the browser and leads you through
     every screenshot: what to type, what to click, and the file name to save it as.
     With --auto the browser screenshots are taken automatically (needs Playwright).
  5. Stops the application and restores data/ to how it was before the run.

Options:
  --name, --id    shown in the terminal banner, so a terminal screenshot shows who ran it
  --eval          also run the evaluations (about 2 minutes) and screenshot the summary
  --auto          take the 10 browser screenshots automatically with Playwright
                  (first: pip install playwright && python -m playwright install chromium)
  --out DIR       where screenshots are saved (default: report/screenshots)
  --port N        port for the web application (default 5000)
  --host H        use 0.0.0.0 when the browser runs on another machine than the app
  --context M     auto (default), mlm (DistilBERT only) or ngram (bigram model only)
  --no-browser    do not open a browser window (open the printed address yourself)
  --no-setup      use the current Python as it is, without creating ./venv
  --report        rebuild report/Technical_Report.docx at the end (installs python-docx)

Only the Python standard library is needed to start this file.
"""
import argparse
import datetime
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))
VENV = os.path.join(ROOT, "venv")
IS_WIN = os.name == "nt"
VENV_PY = os.path.join(VENV, "Scripts" if IS_WIN else "bin", "python.exe" if IS_WIN else "python")

# ------------------------------------------------------------------ the screenshots
# (file, kind, what to do, text to type or None, where it goes in the report)
SAMPLE = "the example text"
SHOTS = [
    ("00_terminal_app_started.png", "terminal",
     "Take a screenshot of THIS terminal window now. It shows the banner with your name, "
     "the operating system, the Python version and the 'Ready ... Contextual model' line.",
     None, "Section 2.1 (proof the application runs in the lab)"),
    ("01_input.png", "browser",
     "In the browser press 'Load example'. Do not press 'Check spelling' yet.",
     None, "Appendix A1"),
    ("02_results.png", "browser",
     "Press 'Check spelling'. Wait for the results, then capture the whole page.",
     None, "Appendix A2"),
    ("03_realword_explanation.png", "browser",
     "Click the highlighted word 'form'. Leave the explanation on 'Spelling + context'.",
     None, "Figure 1, Section 2.2"),
    ("04_lexical_only_explanation.png", "browser",
     "With 'form' still selected, switch the explanation to 'Spelling only'.",
     None, "Appendix A3"),
    ("05_accept_reject_alternative.png", "browser",
     "Switch back to 'Spelling + context'. Click 'bak' and press 'Use' on 'back'. "
     "Then click 'peace' and press 'Reject'.",
     None, "Appendix A4"),
    ("06_final_text.png", "browser",
     "Press 'Confirm final text'.",
     None, "Appendix A5"),
    ("11_terminal_output.png", "terminal",
     "Take a screenshot of THIS terminal window. Scroll up a little if needed so it shows the "
     "ORIGINAL / CORRECTED lines and the FINAL TEXT with your decisions.",
     None, "Section 2.2, under Figure 1 (original and corrected text in the terminal)"),
    ("07_same_word_two_contexts.png", "browser",
     "Clear the text box, paste the text below, press 'Check spelling', then click the FIRST 'bak'.",
     "She went to the bak to deposit her salary. He came bak home late last night.",
     "Appendix A6"),
    ("08_uncertain_original_kept.png", "browser",
     "Clear the text box, paste the text below, press 'Check spelling', then click 'bech'.",
     "We sat on the bech for an hour. The mn arrived late.",
     "Appendix A7"),
    ("09_failure_case_wrong_correction.png", "browser",
     "Clear the text box, paste the text below, press 'Check spelling', then click 'wagged'.",
     "The dog wagged its tale when we came home. We recieved the invoce and payed it the same day.",
     "Appendix A8"),
    ("10_names_and_terms_kept.png", "browser",
     "Clear the text box, paste the text below and press 'Check spelling'. Nothing should be flagged.",
     "Flipkart moved its microservices to Kubernetes last year. Dr Subramanian prescribed metformin.",
     "Appendix A9"),
]

EXPECTED = [
    ("07", "the first 'bak' becomes 'bank' and the second becomes 'back'"),
    ("08", "'bech' is grey (uncertain): the original word is kept and candidates are offered"),
    ("09", "'wagged' is changed to 'tagged' with low confidence (this is a failure case on purpose)"),
    ("10", "no word is highlighted"),
]


def say(text=""):
    print(text, flush=True)


def rule(title=""):
    say("")
    say("=" * 72)
    if title:
        say(title)
        say("=" * 72)


def ask(prompt):
    try:
        return input(prompt)
    except EOFError:
        return ""


# ------------------------------------------------------------------ 1. set-up
def in_venv():
    return sys.prefix != getattr(sys, "base_prefix", sys.prefix)


def run(cmd, **kw):
    say("$ " + " ".join(cmd))
    return subprocess.call(cmd, cwd=ROOT, **kw)


def setup(args):
    """Create ./venv, install the requirements, then re-run this file inside it."""
    if sys.version_info < (3, 9):
        sys.exit("Python 3.9 or newer is needed; this is %s." % platform.python_version())
    rule("Step 1 of 5: virtual environment and requirements")
    if not os.path.exists(VENV_PY):
        if run([sys.executable, "-m", "venv", VENV]) != 0:
            sys.exit("Could not create the virtual environment. On Debian/Ubuntu: sudo apt install python3-venv")
    extras = ["python-docx"] if args.report else []
    if args.auto:
        extras.append("playwright")
    req = open(os.path.join(ROOT, "requirements.txt"), "rb").read() + " ".join(extras).encode()
    stamp = os.path.join(VENV, ".installed-" + hashlib.sha1(req).hexdigest()[:12])
    if os.path.exists(stamp):
        say("Requirements already installed in ./venv.")
    else:
        run([VENV_PY, "-m", "pip", "install", "-q", "--upgrade", "pip"])
        if platform.system() != "Darwin":
            # the default PyTorch wheel on Linux/Windows bundles CUDA (several GB); the CPU build is enough
            if run([VENV_PY, "-m", "pip", "install", "-q", "torch",
                    "--index-url", "https://download.pytorch.org/whl/cpu"]) != 0:
                say("CPU-only PyTorch could not be installed; the default build will be installed instead.")
        if run([VENV_PY, "-m", "pip", "install", "-q", "-r", "requirements.txt"] + extras) != 0:
            sys.exit("pip install failed. Check the internet connection and run this file again.")
        open(stamp, "w").close()
    if args.auto and run([VENV_PY, "-m", "playwright", "install", "chromium"]) != 0:
        say("Playwright's browser could not be installed; the screenshots will be guided instead.")
    say("Continuing inside ./venv ...")
    os.chdir(ROOT)
    sys.exit(subprocess.call([VENV_PY, os.path.abspath(__file__)] + sys.argv[1:] + ["--no-setup"]))


# ------------------------------------------------------------------ 2. environment
def environment(args):
    rule("Step 2 of 5: environment")
    info = {
        "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "os": platform.platform(),
        "os_pretty": os_name(),
        "python": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "machine": platform.machine(),
    }
    from importlib import metadata
    for mod in ("torch", "transformers", "flask", "jellyfish"):
        try:
            info[mod] = metadata.version(mod)
        except metadata.PackageNotFoundError:
            info[mod] = "not installed"
    if args.name:
        info["run_by"] = args.name + (" (%s)" % args.id if args.id else "")
    for k, v in info.items():
        say("%-13s %s" % (k, v))
    return info


def os_name():
    if platform.system() == "Linux":
        try:
            for line in open("/etc/os-release"):
                if line.startswith("PRETTY_NAME="):
                    return line.split("=", 1)[1].strip().strip('"')
        except OSError:
            pass
    if platform.system() == "Darwin":
        return "macOS " + platform.mac_ver()[0]
    return "%s %s" % (platform.system(), platform.release())


def save_environment(info):
    path = os.path.join(ROOT, "report", "lab_environment.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(info, fh, indent=2)
    say("Saved to report/lab_environment.json")


# ------------------------------------------------------------------ 3. evaluation
def evaluate(args, out_dir):
    rule("Step 3 of 5: evaluations (Task A, Task B, figures)")
    env = dict(os.environ)
    if args.context:
        env["SPELL_CONTEXT"] = args.context
    for script in ("evaluate_task_a.py", "evaluate_task_b.py", "make_figures.py"):
        say("Running evaluation/%s ..." % script)
        r = subprocess.run([sys.executable, os.path.join("evaluation", script)], cwd=ROOT, env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        if r.returncode != 0:
            say(r.stderr[-2000:])
            sys.exit("evaluation/%s failed." % script)
    a = json.load(open(os.path.join(ROOT, "evaluation", "results", "task_a_metrics.json")))
    b = json.load(open(os.path.join(ROOT, "evaluation", "results", "task_b_strategy_metrics.json")))
    pert = json.load(open(os.path.join(ROOT, "evaluation", "results", "task_b_perturbation.json")))
    rule("Evaluation summary (compare with the report)")
    say("Task A                                        P      R      F1    CorrAcc  FalseCorr")
    for name, m in a.items():
        o = m["overall"]
        say("%-44s %.3f  %.3f  %.3f  %.3f    %.3f" % (name[:44], o["precision"], o["recall"], o["f1"],
                                                     o["correction_accuracy"], o["false_correction_rate"]))
    s1 = b["strategy_1_lexical"]["C1_decision_consistency"]
    s2 = b["strategy_2_combined"]["C1_decision_consistency"]
    say("Task B  explanation matches the decision: Strategy 1 %d/%d, Strategy 2 %d/%d"
        % (s1["passed"], s1["of"], s2["passed"], s2["of"]))
    pairs = pert.get("pairs", pert) if isinstance(pert, dict) else pert
    try:
        ok = sum(1 for p in pairs if p.get("both_correct"))
        say("Task B  perturbation pairs with both outputs correct: %d/%d" % (ok, len(pairs)))
    except Exception:  # noqa: BLE001 - the summary line is optional
        pass
    say("Report values: baseline F1 0.696 / CorrAcc 0.528 / FalseCorr 0.021; DistilBERT 0.986 / 0.833 / 0.004;")
    say("               Strategy 1 6/13, Strategy 2 13/13; perturbation 7/7.")
    guided_shot(("12_evaluation_output.png", "terminal",
                 "Take a screenshot of THIS terminal window showing the evaluation summary above.",
                 None, "Section 2.4 (optional: evidence the numbers were reproduced)"), out_dir, 0, 0)


# ------------------------------------------------------------------ 4. application
class App:
    def __init__(self, args):
        self.args = args
        self.lines = []
        self.proc = None

    def start(self):
        env = dict(os.environ, PYTHONUNBUFFERED="1")
        cmd = [sys.executable, "app.py", "--host", self.args.host, "--port", str(self.args.port)]
        if self.args.context:
            cmd += ["--context", self.args.context]
        say("$ " + " ".join(cmd[1:]))
        self.proc = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True, bufsize=1)
        threading.Thread(target=self._echo, daemon=True).start()

    def _echo(self):
        for line in self.proc.stdout:
            self.lines.append(line)
            # hide the web server's one-line request log; keep everything the application prints
            if '"GET /' in line or '"POST /' in line or "WARNING: This is a development server" in line \
                    or "Use a production WSGI server" in line:
                continue
            sys.stdout.write(line)
            sys.stdout.flush()

    def wait_ready(self, timeout=900):
        url = "http://127.0.0.1:%d/" % self.args.port
        t0 = time.time()
        while time.time() - t0 < timeout:
            if self.proc.poll() is not None:
                sys.exit("The application stopped. Read the messages above. If the port is busy, use --port 5055.")
            try:
                with urllib.request.urlopen(url, timeout=2) as r:
                    if r.status == 200:
                        return
            except Exception:  # noqa: BLE001 - not up yet
                time.sleep(1)
        sys.exit("The application did not start within %d seconds." % timeout)

    def model(self):
        for line in self.lines:
            if line.startswith("Ready."):
                return line.split("Contextual model:", 1)[-1].strip()
        return "unknown"

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(10)
            except subprocess.TimeoutExpired:
                self.proc.kill()


def banner(info, model, url):
    rule("Intelligent Spell Checker: running")
    if info.get("run_by"):
        say("Run by        %s" % info["run_by"])
    say("Date          %s" % info["date"])
    say("OS            %s" % info["os_pretty"])
    say("Python        %s   PyTorch %s   Transformers %s" % (info["python"], info["torch"], info["transformers"]))
    say("Model         %s" % model)
    say("Address       %s" % url)
    if "distilbert" not in model.lower():
        say("")
        say("!! The DistilBERT model is NOT in use, so the results will match the report's 'bigram' row,")
        say("!! not the DistilBERT row, and some screenshots will differ from the report's captions.")
        say("!! Fix: allow internet access to huggingface.co, or copy the model folder by hand and run")
        say("!!      SPELL_MLM_MODEL=/path/to/distilbert-base-uncased python run_demo.py")
    say("=" * 72)


def guided_shot(shot, out_dir, i, n):
    name, kind, todo, text, where = shot
    say("")
    say("-" * 72)
    say("Screenshot %s%s  [%s]  -> goes in: %s" % (("%d/%d  " % (i, n)) if n else "", name, kind, where))
    say("-" * 72)
    say(todo)
    if text:
        say("")
        say("    " + text)
        say("")
    target = os.path.join(out_dir, name)
    say("Save it as:  %s" % target)
    while True:
        a = ask("Press Enter when saved (s = skip, q = quit) ... ").strip().lower()
        if a == "q":
            raise KeyboardInterrupt
        if a == "s" or os.path.exists(target):
            return
        stem = os.path.splitext(target)[0]
        other = [e for e in (".jpg", ".jpeg", ".PNG", ".JPG") if os.path.exists(stem + e)]
        if other:
            say("Found %s%s; the report needs .png. Save it again as PNG, or press s." % (os.path.basename(stem), other[0]))
        else:
            say("No file at %s yet. Save it there (or press s to skip)." % target)


def auto_browser_shots(url, out_dir):
    """Take the 10 browser screenshots with Playwright. Returns False if Playwright is not usable."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        say("Playwright is not installed, so the screenshots will be guided instead.")
        return False
    say("Taking the browser screenshots automatically ...")
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            p = b.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=2)
            shot = lambda f, full=True: (p.screenshot(path=os.path.join(out_dir, f), full_page=full), say("  saved " + f))
            p.goto(url)
            p.click("#sample")
            shot("01_input.png", False)
            p.click("#check")
            p.wait_for_selector("#results:not([hidden])", timeout=120000)
            shot("02_results.png")
            p.click('#marked mark:has-text("form")')
            shot("03_realword_explanation.png")
            p.click('[data-strategy="lexical"]')
            shot("04_lexical_only_explanation.png")
            p.click('[data-strategy="combined"]')
            p.click('#marked mark:has-text("bak")')
            p.click('#detail-body button[data-use="back"]')
            p.click('#marked mark:has-text("peace")')
            p.click('[data-act="reject"]')
            shot("05_accept_reject_alternative.png")
            p.click("#finalize")
            p.wait_for_function("document.getElementById('final-status').textContent.length > 0")
            shot("06_final_text.png")
            for f, _, _, text, _ in SHOTS:
                if text is None:
                    continue
                word = {"07": "bak", "08": "bech", "09": "wagged"}.get(f[:2])
                p.goto(url)
                p.fill("#input", text)
                p.click("#check")
                p.wait_for_selector("#results:not([hidden])", timeout=120000)
                if word:
                    p.click('#marked mark:has-text("%s")' % word)
                shot(f)
            b.close()
        return True
    except Exception as e:  # noqa: BLE001 - fall back to the guided screenshots
        say("Automatic screenshots failed (%s). Continuing with guided screenshots." % e)
        return False


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description="Set up, run and screenshot the spell checker.")
    ap.add_argument("--name", default="")
    ap.add_argument("--id", default="")
    ap.add_argument("--eval", action="store_true")
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--out", default=os.path.join("report", "screenshots"))
    ap.add_argument("--port", type=int, default=5000)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--context", choices=["auto", "mlm", "ngram"], default=None)
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--no-setup", action="store_true")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    os.chdir(ROOT)
    if not args.no_setup and not in_venv():
        setup(args)  # re-runs this file inside ./venv and exits

    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)

    # keep data/ as it was: the run adds feedback and may add dictionary words
    data = os.path.join(ROOT, "data")
    udict = os.path.join(data, "user_dictionary.txt")
    feedback = os.path.join(data, "feedback.jsonl")
    udict_before = open(udict, encoding="utf-8").read() if os.path.exists(udict) else None
    feedback_existed = os.path.exists(feedback)

    info = environment(args)
    if args.eval:
        evaluate(args, out_dir)
    else:
        rule("Step 3 of 5: evaluations skipped (add --eval to run them)")

    rule("Step 4 of 5: web application and screenshots")
    app = App(args)
    url = "http://%s:%d/" % ("127.0.0.1" if args.host in ("0.0.0.0", "127.0.0.1") else args.host, args.port)
    try:
        app.start()
        say("Starting ... the first start downloads the DistilBERT model (about 270 MB) and can take a few minutes.")
        app.wait_ready()
        info["context_model"] = app.model()
        save_environment(info)
        banner(info, info["context_model"], url)
        if args.host == "0.0.0.0":
            say("The app listens on all addresses: open http://<this machine's address>:%d from the other machine." % args.port)

        n = len(SHOTS)
        auto_done = args.auto and auto_browser_shots(url, out_dir)
        if not auto_done and not args.no_browser:
            webbrowser.open(url)
        for i, shot in enumerate(SHOTS, 1):
            if auto_done and shot[1] == "browser":
                continue
            if auto_done and shot[0] == "11_terminal_output.png":
                say("(The automatic run also printed ORIGINAL / CORRECTED / FINAL TEXT lines above.)")
            guided_shot(shot, out_dir, i, n)

        rule("Check the screenshots against the report's captions")
        for num, what in EXPECTED:
            say("  %s: %s" % (num, what))
        say("If one differs, the report text for that case has to change too.")
    except KeyboardInterrupt:
        say("\nStopped.")
    finally:
        app.stop()
        if udict_before is not None:
            with open(udict, "w", encoding="utf-8") as fh:
                fh.write(udict_before)
        if not feedback_existed and os.path.exists(feedback):
            os.remove(feedback)

    rule("Step 5 of 5: done")
    have = sorted(f for f in os.listdir(out_dir) if f.endswith(".png"))
    missing = [s[0] for s in SHOTS if s[0] not in have]
    say("Screenshots in %s: %d of %d" % (out_dir, len([s for s in SHOTS if s[0] in have]), len(SHOTS)))
    if missing:
        say("Missing: " + ", ".join(missing))
    say("data/ was restored (test dictionary words and feedback from this run removed).")
    if args.report:
        default_out = os.path.abspath(os.path.join(ROOT, "report", "screenshots"))
        if out_dir != default_out:
            say("Note: build_report.py reads report/screenshots/, so copy the screenshots there first.")
        if subprocess.call([sys.executable, os.path.join("report", "build_report.py")], cwd=ROOT) == 0:
            say("Report rebuilt: report/Technical_Report.docx")
    else:
        say("To rebuild the report with these screenshots:  python run_demo.py --report  "
            "(or: pip install python-docx; python report/build_report.py)")


if __name__ == "__main__":
    main()
