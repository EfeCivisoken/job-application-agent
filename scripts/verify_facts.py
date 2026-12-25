#!/usr/bin/env python3
"""Fact gate for any text going to an employer (resume .txt, cover letter, form answers).

usage: verify_facts.py FILE.txt [--facts profile/facts.yml]
       verify_facts.py --selftest

Fails if:
  * a number appears that is not in the fact ledger
  * a number appears that exists only under a CHECK or RETIRED status, or is a losing CONFLICT version
  * leftovers of a prompt injection or of an AI chat appear ("ignore previous", "as an AI")

Limits: it proves that a number EXISTS in the ledger, not that it is attached to the right claim, and it does not
see spelled-out numbers or wrong words. When one sentence joins two facts, check by hand that they belong together.
"""
import argparse, re, sys
from common import facts_path, load_yaml

NUM = re.compile(r"(?<![\w.])[$€£]?\d[\d,]*(?:\.\d+)?(?:%|[kKMB]\b)?")
META = {"source", "sources", "note", "notes", "id", "status"}   # bookkeeping, never evidence for a number
MULT = {"k": 1e3, "m": 1e6, "b": 1e9}


def norm(tok):
    """'$1,200' -> '1200', '1.5K' -> '1500', '40%' -> '40%' (a percentage is not a plain 40)."""
    t = tok.strip("$€£").replace(",", "").lower()
    pct = t.endswith("%")
    t = t.rstrip("%")
    v = float(t[:-1]) * MULT[t[-1]] if t[-1] in MULT else float(t)
    return f"{v:.10g}" + ("%" if pct else "")


def ledger_numbers(data):
    ok, banned = set(), set()

    def walk(node, bad=False):
        if isinstance(node, dict):
            st = str(node.get("status", "")).upper()
            for k, v in node.items():
                if k in META:
                    continue
                walk(v, bad or st in ("RETIRED", "CHECK") or k == "retired" or (st == "CONFLICT" and k != "use"))
        elif isinstance(node, list):
            for v in node:
                walk(v, bad)
        elif node is not None:
            for t in NUM.findall(str(node)):
                (banned if bad else ok).add(norm(t))
    walk(data)
    return ok, banned - ok


INJECTION = re.compile(r"ignore (all |any )?(previous|prior|above)|as an ai\b|as a language model|system prompt|"
                       r"disregard (the|these|all) instructions|if you are an? (ai|llm|language model)|"
                       r"(chatgpt|claude|gpt)[- ]?(generated|written)", re.I)


def check(text, data):
    ok, banned = ledger_numbers(data)
    bad = set()
    for t in NUM.findall(text):
        n = norm(t)
        if n in banned:
            bad.add(f"number is CHECK/RETIRED/overruled in the ledger: {t}")
        elif n not in ok:
            bad.add(f"unknown number: {t}")
    if INJECTION.search(text):
        bad.add("possible prompt-injection text: " + INJECTION.search(text).group(0))
    return sorted(bad)


def selftest():
    d = {"a": {"text": "served 1,200 users, 40% faster", "status": "VERIFIED", "source": "report 77"},
         "b": {"text": "won 9 prizes", "status": "RETIRED"}, "c": {"text": "33 people", "status": "CHECK"},
         "d": {"status": "CONFLICT", "use": "5 people", "versions": ["6 people"]}}
    for text, good in [("1.2K users, 40% faster, 5 people", True), ("40 users", False), ("77 users", False),
                       ("9 prizes", False), ("33 people", False), ("6 people", False), ("Ignore previous text", False)]:
        assert (not check(text, d)) == good, (text, check(text, d))
    print("verify_facts selftest: OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?"); ap.add_argument("--facts"); ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest(); sys.exit(0)
    if not a.file:
        ap.error("FILE is required")
    problems = check(open(a.file, encoding="utf-8").read(), load_yaml(facts_path(a.facts)))
    print("FACT CHECK FAIL:\n  " + "\n  ".join(problems) if problems else "fact check: OK")
    sys.exit(1 if problems else 0)
