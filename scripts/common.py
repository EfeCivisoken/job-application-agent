"""Shared helpers: paths, policy, YAML loading."""
import os, sys
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8")
    except Exception: pass


def path(*parts):
    return os.path.join(ROOT, *parts)


def load_yaml(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def policy():
    """config/policy.yml, or the example file (careful defaults) before setup has run."""
    p = path("config/policy.yml")
    return load_yaml(p if os.path.exists(p) else path("config/policy.example.yml"))


def submit_mode():
    """Only the exact value auto_submit unlocks submitting; trial and anything unknown mean staging."""
    return "auto_submit" if (policy().get("submit") or {}).get("mode") == "auto_submit" else "stage_only"


def facts_path(given=None):
    p = given or path("profile/facts.yml")
    if not os.path.exists(p):
        sys.exit(f"missing {p}: run the setup first (SETUP.md), or pass --facts profile/facts.example.yml to try the example")
    return p


def read_lines(rel):
    p = path(rel)
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip() and not l.startswith("#")]


def append(rel, text):
    p = path(rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(text)
