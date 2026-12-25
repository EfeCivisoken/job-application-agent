#!/usr/bin/env python3
"""Read and change config/policy.yml (comments are kept).

  policy.py init [--preset max_automation]   create config/policy.yml from the example, optionally with a preset
  policy.py show | check
  policy.py set section.key=value [...]      e.g. apply.min_fit=4   search.lanes="[software, data]"
  policy.py trial-approve ID                 the USER approved staged application ID (trial mode)
  policy.py trial-finish auto|stage          the user's answer after the trial: switch to auto_submit, or stay with staging
"""
import argparse, json, os, re, shutil, sys
import yaml
from common import load_yaml, path, policy

LIVE, EXAMPLE = path("config/policy.yml"), path("config/policy.example.yml")
CHOICES = {"submit.mode": {"stage_only", "trial", "auto_submit"}, "apply.refuses_sponsorship": {"skip", "apply"},
           "apply.unclear_sponsorship": {"skip", "apply"}, "search.scan_every": {"manual", "daily", "12h", "6h"},
           "apply.needs_sponsorship": {True, False, None}}


def problems(p):
    ref, out = load_yaml(EXAMPLE), []
    for sec, vals in p.items():
        for k, v in (vals or {}).items():
            name = f"{sec}.{k}"
            if k not in (ref.get(sec) or {}):
                out.append(f"unknown key {name} (the fixed floor in CLAUDE.md is not configurable)"); continue
            if name in CHOICES:
                if v not in CHOICES[name]: out.append(f"{name}: {v!r} not in {sorted(map(str, CHOICES[name]))}")
            elif type(v) is not type(ref[sec][k]):
                out.append(f"{name}: expected {type(ref[sec][k]).__name__}, got {v!r}")
    out += [f"missing {s}.{k}" for s in ref for k in ref[s] if k not in (p.get(s) or {})]
    return out


def set_line(text, name, value):
    sec, _, key = name.partition(".")
    out, cur, done = [], None, False
    for ln in text.splitlines():
        m = re.match(r"(\w+):", ln)
        if m: cur = m[1]
        m = re.match(rf"(  {re.escape(key)}:) ?(.*?)(\s+#.*)?$", ln)
        if cur == sec and m and not done and sec != "scoring":
            ln, done = f"{m[1]} {json.dumps(value, ensure_ascii=False)}{m[3] or ''}", True
        out.append(ln)
    if not done:
        sys.exit(f"no such setting: {name}")
    return "\n".join(out) + "\n"


def apply(changes):
    if not os.path.exists(LIVE): sys.exit("no config/policy.yml yet: run `policy.py init`")
    with open(LIVE, encoding="utf-8") as f: text = f.read()
    for k, v in changes.items(): text = set_line(text, k, v)
    bad = problems(yaml.safe_load(text))
    if bad: sys.exit("not saved:\n  " + "\n  ".join(bad))
    with open(LIVE + ".tmp", "w", encoding="utf-8") as f: f.write(text)
    os.replace(LIVE + ".tmp", LIVE)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("init").add_argument("--preset"); sp.add_parser("show"); sp.add_parser("check")
    sp.add_parser("set").add_argument("kv", nargs="+")
    sp.add_parser("trial-approve").add_argument("id")
    sp.add_parser("trial-finish").add_argument("choice", choices=["auto", "stage"])
    o = ap.parse_args()
    if o.cmd == "init":
        if os.path.exists(LIVE): sys.exit("config/policy.yml already exists; not touched")
        preset = load_yaml(path(f"config/presets/{o.preset}.yml")) if o.preset else {}
        shutil.copy(EXAMPLE, LIVE)
        apply({f"{s}.{k}": v for s, d in preset.items() for k, v in d.items()}); print("created config/policy.yml")
    elif o.cmd == "set":
        ch = {}
        for kv in o.kv:
            k, eq, v = kv.partition("=")
            if not eq: sys.exit(f"expected key=value, got {kv!r}")
            ch[k] = yaml.safe_load(v) if v else ""
        apply(ch); print("saved", ", ".join(ch))
    elif o.cmd == "trial-approve":
        s = policy()["submit"]
        if s["mode"] != "trial": sys.exit("not in trial mode")
        ids = list(dict.fromkeys([*map(str, s["trial_ids"]), o.id]))
        apply({"submit.trial_ids": ids, "submit.trial_done": len(ids)})
        print(f"trial: {len(ids)} of {s['trial_n']} approved" + (
            ". Ask the user once: switch to auto-submit? Then run trial-finish." if len(ids) >= s["trial_n"] else ""))
    elif o.cmd == "trial-finish":
        s = policy()["submit"]
        if s["mode"] != "trial": sys.exit("not in trial mode")
        if o.choice == "auto" and s["trial_done"] < s["trial_n"]:
            sys.exit(f"REFUSED: only {s['trial_done']} of {s['trial_n']} trial applications approved")
        apply({"submit.mode": "auto_submit" if o.choice == "auto" else "stage_only", "submit.trial_asked": True}); print("saved")
    else:
        if o.cmd == "show": print(yaml.safe_dump(policy(), allow_unicode=True, sort_keys=False))
        bad, lanes = problems(policy()), policy()["search"]["lanes"]
        for f in policy()["scoring"]["families"]:
            if f["lane"] not in lanes: print(f"WARN scoring family {f['label']!r} uses lane {f['lane']!r}, which is not in search.lanes")
        if policy()["apply"]["needs_sponsorship"] is None:
            print("WARN apply.needs_sponsorship is not set: postings that refuse sponsorship are not filtered out yet")
        print("policy check: OK" if not bad else "policy check FAIL:\n  " + "\n  ".join(bad)); sys.exit(bool(bad))


if __name__ == "__main__":
    main()
