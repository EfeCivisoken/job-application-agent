#!/usr/bin/env python3
"""Checks that everything is ready and says in plain English how to fix what is not.

  python3 scripts/doctor.py             everything
  python3 scripts/doctor.py --install   only the installation (before the interview)

Changes nothing except a small test file it removes again. Exit code 0 = no FAIL.
"""
import glob, os, platform, subprocess, sys
from pathlib import Path

# Standard library only up here: this file must run even when nothing is installed yet.
ROOT = Path(__file__).resolve().parent.parent
VENV_PY = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
results = []


def report(status, what, fix=""):
    results.append(status)
    print("%-4s  %s" % (status, what))
    if fix and status != "PASS":
        print("      Fix: " + fix)


def system_name():
    if sys.platform == "darwin": return "macOS"
    if os.name == "nt": return "Windows"
    if "microsoft" in platform.release().lower(): return "Windows with WSL"
    return "Linux"


def check_install(name):
    v = "%d.%d" % sys.version_info[:2]
    new = "install the newest Python from https://www.python.org/downloads/, then open a new terminal" if name in ("macOS", "Windows") \
        else "run: sudo apt update && sudo apt install python3 python3-venv (Ubuntu 22.04 or newer)"
    report("PASS" if sys.version_info >= (3, 10) else "FAIL", "Python %s (3.10 or newer is needed)" % v, new)
    if name == "Windows":
        report("WARN", "Windows without WSL: the browser helper is not supported here", "follow the Windows part of docs/START_HERE.md, or skip form filling")
    if not VENV_PY.exists():
        report("FAIL", "the project's own Python folder (.venv) is missing",
               "run: python3 -m venv .venv" + ("" if name in ("macOS", "Windows") else "   (if that fails: sudo apt install python3-venv)"))
        return
    report("PASS", "the project's own Python folder (.venv) exists")
    missing = []
    for mod, pkg in (("yaml", "PyYAML"), ("jinja2", "Jinja2"), ("pypdf", "pypdf"), ("playwright", "playwright")):
        try: __import__(mod)
        except ImportError: missing.append(pkg)
    pip = "%s -m pip install -r requirements.txt" % VENV_PY.relative_to(ROOT).as_posix()
    report("FAIL" if missing else "PASS", "Python packages" + (" missing: " + ", ".join(missing) if missing else ""), "run: " + pip)
    if "playwright" in missing: return
    from playwright.sync_api import sync_playwright
    try:
        with sync_playwright() as p:
            exe = p.chromium.executable_path
            if not os.path.exists(exe):
                report("FAIL", "the project's browser (Chromium) is not installed", "run: %s -m playwright install chromium" % VENV_PY.relative_to(ROOT).as_posix())
                return
            for path in (None, exe):   # the small one makes PDFs, the full one fills forms
                b = p.chromium.launch(executable_path=path, args=["--headless=new"] if path else [])
                pg = b.new_page(); pg.set_content("<p>hello</p>")
                assert pg.inner_text("p") == "hello"
                b.close()
        report("PASS", "the project's browser (Chromium) starts")
    except Exception as e:
        first = (str(e).strip().splitlines() or [type(e).__name__])[0][:160]
        fix = "run: %s -m playwright install chromium" % VENV_PY.relative_to(ROOT).as_posix()
        if name in ("Linux", "Windows with WSL"):
            fix += "   and then: sudo %s -m playwright install-deps chromium" % VENV_PY.relative_to(ROOT).as_posix()
        report("FAIL", "Chromium does not start: " + first, fix)
    if name == "Windows with WSL" and str(ROOT).startswith("/mnt/"):
        report("WARN", "the project lies on the Windows drive, which is slow from WSL", "move the folder into your Linux home folder")
    display = os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")
    if name in ("Linux", "Windows with WSL") and not display:
        report("WARN", "no screen found: the visible browser window cannot open, only the hidden one", "on Windows run `wsl --update` in PowerShell and restart; on Linux work in a desktop session")


def check_folders():
    bad = []
    for d in ("config", "data", "inbox", "memory", "profile", "resumes", "resumes/send", "resumes/out"):
        t = ROOT / d / ".write_test"
        try:
            t.parent.mkdir(parents=True, exist_ok=True); t.write_text("ok"); t.unlink()
        except OSError: bad.append(d)
    report("FAIL" if bad else "PASS", "can write to the project folders" + (": not " + ", ".join(bad) if bad else ""),
           "move the project folder to your own home or Documents folder and open it again there")


def check_example():
    r = subprocess.run([str(VENV_PY), "scripts/build_resume.py", "resumes/lanes/example.yml", "--facts", "profile/facts.example.yml"],
                       cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    report("PASS" if r.returncode == 0 else "FAIL", "the example resume builds",
           "show Claude this message: " + ((r.stdout + r.stderr).strip()[-300:]))


def check_profile():
    r = subprocess.run([str(VENV_PY), "scripts/policy.py", "check"], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")
    ok = (ROOT / "config/policy.yml").exists() and r.returncode == 0
    report("PASS" if ok else "FAIL", "your settings (config/policy.yml)", "ask Claude: \"continue the setup\"" + ("" if r.returncode == 0 else " | " + r.stdout.strip()[-200:]))
    import yaml
    for rel, what in (("profile/facts.yml", "your facts"), ("profile/answers.yml", "your form answers")):
        p = ROOT / rel
        try: ok = bool(yaml.safe_load(p.read_text(encoding="utf-8"))) and "example.edu" not in p.read_text(encoding="utf-8")
        except (OSError, yaml.YAMLError): ok = False
        report("PASS" if ok else "FAIL", "%s (%s)" % (what, rel), "ask Claude: \"continue the setup\"")
    if (ROOT / "profile/answers.yml").exists():
        text = (ROOT / "profile/answers.yml").read_text(encoding="utf-8")
        n = sum(1 for l in text.splitlines() if l.split("#")[0].rstrip().endswith(": ASK"))
        if n: report("WARN", "%d form answers are still open" % n, "ask Claude: \"what do you need from me?\"")
    sent = [f for f in glob.glob(str(ROOT / "resumes/send/*/*.pdf"))]
    report("PASS" if sent else "FAIL", "your finished resume (resumes/send/)", "ask Claude: \"build my resume\"")
    report("PASS" if (ROOT / "data/tracker.csv").exists() else "FAIL", "your list of applications (data/tracker.csv)", "ask Claude: \"continue the setup\"")
    if "{{NAME}}" in (ROOT / "CLAUDE.md").read_text(encoding="utf-8"):
        report("FAIL", "CLAUDE.md does not know your name yet", "ask Claude: \"continue the setup\"")


def main():
    if "-h" in sys.argv or "--help" in sys.argv:
        print(__doc__); return 0
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass
    # Use the project's own Python when it exists, so that `python3 scripts/doctor.py` always checks the right one.
    if VENV_PY.exists() and Path(sys.prefix).resolve() != (ROOT / ".venv").resolve():
        return subprocess.run([str(VENV_PY), str(Path(__file__).resolve())] + sys.argv[1:]).returncode
    name = system_name()
    print("System: %s\nFolder: %s\n" % (name, ROOT))
    check_install(name); check_folders()
    if "FAIL" not in results: check_example()
    if "--install" not in sys.argv:
        if VENV_PY.exists() and "FAIL" not in results[:3]: check_profile()
    n = results.count("FAIL")
    print("\n" + ("All good." if not n else "%d thing%s to fix. Start with the first FAIL, then run this again." % (n, "s" * (n > 1))))
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
