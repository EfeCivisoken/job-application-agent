#!/usr/bin/env python3
"""Self-improvement loop (Reflexion-style reflections -> a curated playbook).

  lessons.py reflect --tag FORM_ERROR --what "..." --evidence "tracker #12 / quote" [--rule "proposed rule"] [--scope global|lane:example|ats:workday] [--user]
  lessons.py curate      group reflections by (tag, normalized rule); promote when seen >=2 times or --user; print what changed
  lessons.py hit L007    lesson helped (bump +)
  lessons.py miss L007   lesson was wrong/harmful (bump -); retired automatically when harmful > helpful and harmful >= 2
  lessons.py show

memory/lessons.md lines look like:
  - [L007] rule text | scope | +3/-0 | evidence: tracker #12, #40 | since 2026-12-01
"""
import argparse, datetime as dt, json, os, re, sys
from common import path
from collections import defaultdict

REF = path("memory/reflections.jsonl")
LES = path("memory/lessons.md")
TAGS = {"FACT", "KEYWORD_GAP", "DEAD_POSTING", "WRONG_LANE", "ELIGIBILITY", "LAYOUT", "FORM_ERROR", "OVERSCORE",
        "MISSED_DEADLINE", "INJECTION", "BLOCKED", "TOOLING", "PROCESS", "WIN"}
LINE = re.compile(r"^- \[(L\d{3})\] (.*?) \| (.*?) \| \+(\d+)/-(\d+) \| evidence: (.*?) \| since (\S+)( \| RETIRED)?$")
EMPLOYER_FACING = ("resume", "bullet", "cover", "answer", "score", "fit", "threshold", "lane")


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", (s or "").lower()).strip()[:80]


def read_lessons():
    if not os.path.exists(LES):
        return [], [], []
    head, items, tail = [], [], []
    for ln in open(LES, encoding="utf-8").read().splitlines():
        m = LINE.match(ln)
        if m:
            items.append(dict(id=m[1], rule=m[2], scope=m[3], plus=int(m[4]), minus=int(m[5]), ev=m[6], since=m[7],
                              retired=bool(m[8])))
        elif not items:
            head.append(ln)
        elif ln.strip():
            tail.append(ln)   # hand-written lines are kept
    return head, items, tail


def write_lessons(head, items, tail):
    out = head[:] if head else ["# Lessons (curated playbook). Edit via scripts/lessons.py only.", ""]
    for i in sorted(items, key=lambda x: (x["retired"], x["scope"], x["id"])):
        out.append(f"- [{i['id']}] {i['rule']} | {i['scope']} | +{i['plus']}/-{i['minus']} | evidence: {i['ev']} | "
                   f"since {i['since']}" + (" | RETIRED" if i["retired"] else ""))
    if tail: out += [""] + tail
    with open(LES, "w", encoding="utf-8") as f: f.write("\n".join(out) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("reflect")
    r.add_argument("--tag", required=True); r.add_argument("--what", required=True); r.add_argument("--evidence", required=True)
    r.add_argument("--rule", default=""); r.add_argument("--scope", default="global"); r.add_argument("--user", action="store_true")
    sp.add_parser("curate"); sp.add_parser("show")
    h = sp.add_parser("hit"); h.add_argument("id")
    m = sp.add_parser("miss"); m.add_argument("id")
    o = ap.parse_args()
    os.makedirs(os.path.dirname(REF), exist_ok=True)

    if o.cmd == "reflect":
        if o.tag not in TAGS:
            sys.exit(f"tag must be one of {sorted(TAGS)}")
        rec = dict(ts=dt.datetime.now().isoformat(timespec="seconds"), tag=o.tag, what=o.what, evidence=o.evidence.replace('|', '/'),
                   rule=o.rule.replace('|', '/').replace('\n', ' '), scope=o.scope, user=o.user, curated=False)
        open(REF, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
        print("reflection logged")
    elif o.cmd == "curate":
        recs = [json.loads(x) for x in open(REF, encoding="utf-8")] if os.path.exists(REF) else []
        head, items, tail = read_lessons()
        by_rule = {norm(i["rule"]): i for i in items if not i["retired"]}
        groups = defaultdict(list)
        for x in recs:
            if not x.get("curated") and not x.get("proposed") and x.get("rule"):
                groups[(norm(x["rule"]), x["scope"])].append(x)
        changed, needs_ok = [], []
        for (nr, scope), xs in groups.items():
            ev = ", ".join(sorted({x["evidence"][:40] for x in xs}))
            if nr in by_rule:
                by_rule[nr]["plus"] += len(xs); by_rule[nr]["ev"] = (by_rule[nr]["ev"] + ", " + ev)[:160]
                changed.append(f"bumped {by_rule[nr]['id']} +{len(xs)}")
            elif len(xs) >= 2 or any(x.get("user") for x in xs):
                rule = xs[0]["rule"]
                if any(w in rule.lower() for w in EMPLOYER_FACING) and not any(x.get("user") for x in xs):
                    for x in xs: x["proposed"] = True   # ask once
                    needs_ok.append(f"Proposed rule ({scope}): {rule}  [evidence: {ev}]")
                    continue
                nid = "L%03d" % (max([int(i["id"][1:]) for i in items] + [0]) + 1)
                items.append(dict(id=nid, rule=rule, scope=scope, plus=len(xs), minus=0, ev=ev[:160],
                                  since=dt.date.today().isoformat(), retired=False))
                by_rule[nr] = items[-1]; changed.append(f"new {nid}: {rule}")
            else:
                continue
            for x in xs:
                x["curated"] = True
        open(REF, "w", encoding="utf-8").write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in recs))
        write_lessons(head, items, tail)
        if needs_ok:
            with open(path("NEEDS_ME.md"), "a", encoding="utf-8") as f:
                for n in needs_ok:
                    f.write(f"- [ ] {n}\n")
        live = [i for i in items if not i["retired"]]
        print("\n".join(changed) or "no changes", f"\nlessons live: {len(live)}" + (" (over 60: merge/retire some)" if len(live) > 60 else ""))
        if needs_ok:
            print(f"{len(needs_ok)} employer-facing rule(s) sent to NEEDS_ME.md for approval")
    elif o.cmd in ("hit", "miss"):
        head, items, tail = read_lessons()
        i = next((x for x in items if x["id"] == o.id), None) or sys.exit(f"no lesson {o.id}")
        if o.cmd == "hit": i["plus"] += 1
        else:
            i["minus"] += 1
            if i["minus"] >= 2 and i["minus"] > i["plus"]:
                i["retired"] = True
        write_lessons(head, items, tail); print(o.cmd, o.id, f"+{i['plus']}/-{i['minus']}", "RETIRED" if i["retired"] else "")
    elif o.cmd == "show":
        print(open(LES, encoding="utf-8").read() if os.path.exists(LES) else "(no lessons yet)")


if __name__ == "__main__":
    main()
