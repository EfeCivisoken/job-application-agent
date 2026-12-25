#!/usr/bin/env python3
"""Single writer for data/tracker.csv.

  tracker.py init                                              create an empty tracker
  tracker.py add  --company X --role Y [--field value ...]      add or update (dedupe on URL, then company+role)
  tracker.py merge [FILES]                                     merge data/additions/*.jsonl that have a .done marker
  tracker.py set  ID field=value [field=value ...]
  tracker.py note ID "text"                                    append to notes
  tracker.py applied ID [--resume PATH] [--answers PATH]       mark Applied and log it in data/submitted.md
  tracker.py get  ID
  tracker.py list [--status S] [--cat A] [--min-fit 3]         compact listing
  tracker.py summary                                           counts + deadlines in the next 14 days
  tracker.py delete ID --reason "..."                          logged in data/deleted.log
  tracker.py export                                            sorted CSV + no-sponsor CSV in data/export/

Use another file (e.g. the example):  tracker.py --file data/tracker.example.csv summary
"""
import argparse, csv, datetime as dt, glob, json, os, re, shutil, sys
from collections import Counter
from common import ROOT, append, path, policy

CSV = path("data/tracker.csv")
COLS = ["id", "company", "category", "role", "team", "location", "cycle", "grad_req", "url", "date_posted",
        "deadline", "pay", "sponsor_flag", "sponsor_evidence", "fit", "fit_reason", "lane", "status", "notes",
        "resume_file", "source", "checked", "updated"]
STATUSES = {"To apply", "Staged", "Applied", "Needs me", "OA", "Interview", "Offer", "Rejected", "Closed",
            "Ineligible", "Watchlist"}
SPONSOR = {"SPONSORS", "LIKELY", "STEM-ONLY", "NO", "UNKNOWN", ""}


def load(p=None):
    p = p or CSV
    if not os.path.exists(p):
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save(rows, p=None):
    p = p or CSV
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c) or "" for c in COLS})
    os.replace(tmp, p)


def norm_url(u):
    """Keep the query string (job ids often live there, e.g. ?gh_jid=123); drop fragments and tracking params."""
    u = re.sub(r"#.*$", "", (u or "").strip().lower())
    u = re.sub(r"([?&])(utm_[^=&]+|gh_src|source|ref)=[^&]*", r"\1", u)
    u = re.sub(r"&&+", "&", u).replace("?&", "?")
    return re.sub(r"[?&]+$", "", u).rstrip("/")


def comp(name):
    return re.sub(r"\W+", "", (name or "").lower())


def key(r):
    return comp(r.get("company")), re.sub(r"\W+", "", (r.get("role") or "").lower())


def validate(r):
    s, errs = policy()["search"], []
    if r.get("status") and r["status"] not in STATUSES:
        errs.append(f"bad status {r['status']!r}")
    if (r.get("sponsor_flag") or "") not in SPONSOR:
        errs.append(f"bad sponsor_flag {r['sponsor_flag']!r}")
    cycles = s.get("cycles") or []
    if cycles and r.get("cycle") and r["cycle"] not in cycles:
        errs.append(f"bad cycle {r['cycle']!r} (policy.yml has {cycles})")
    if r.get("fit") and r["fit"] not in {"1", "2", "3", "4", "5"}:
        errs.append(f"bad fit {r['fit']!r}")
    m = re.search(r"summer (20\d\d)|(20\d\d) summer", r.get("role") or "", re.I)
    if m and s.get("grad_year") and re.search(r"\bintern", r["role"], re.I) and int(m[1] or m[2]) >= int(s["grad_year"]):
        errs.append("summer internship in or after the graduation year: check eligibility")
    return errs


def upsert(rows, new):
    today = dt.date.today().isoformat()
    new = {k: (str(v).strip() if v is not None else "") for k, v in new.items() if k in COLS}
    if not new.get("company") or not new.get("role"):
        raise ValueError("company and role are required")
    errs = validate(new)
    if errs:
        new["notes"] = (new.get("notes", "") + " | VALIDATION: " + "; ".join(errs)).strip(" |")
    nu, hit = norm_url(new.get("url")), None
    for r in rows:
        ru = norm_url(r.get("url"))
        if nu and ru == nu:
            hit = r; break
        # same company+role only merges when URLs don't disagree (multi-city postings have distinct URLs)
        if key(r) == key(new) and not (nu and ru and nu != ru) and \
                (not new.get("location") or not r.get("location") or new["location"] == r["location"]):
            hit = r; break
    if hit:
        for k, v in new.items():
            if k == "notes":
                if v and v not in hit.get("notes", ""):
                    hit["notes"] = (hit.get("notes", "") + " | " + v).strip(" |")
            elif k == "status" and hit.get("status") not in ("", "To apply", "Watchlist"):
                continue  # never move a progressed row (Applied/OA/Rejected/...) back
            elif k == "source" and hit.get("source"):
                continue  # keep the first source
            elif v and k != "id":
                hit[k] = v
        hit["updated"] = today
        return hit["id"], False
    new["id"] = str(max([int(r["id"]) for r in rows if (r.get("id") or "").isdigit()] + [0]) + 1)
    new["status"] = new.get("status") or "To apply"
    new["updated"] = today
    new["checked"] = new.get("checked") or today
    rows.append(new)
    return new["id"], True


def log_submitted(r, resume="", answers=""):
    if not os.path.exists(path("data/submitted.md")):
        append("data/submitted.md", "# Submitted applications\n\n| date | id | company | role | resume | answers |\n|---|---|---|---|---|---|\n")
    clean = lambda s: str(s or "").replace("|", "/")
    append("data/submitted.md", f"| {dt.date.today().isoformat()} | {r['id']} | {clean(r['company'])} | "
                                f"{clean(r['role'])[:60]} | {resume} | {answers} |\n")


def sort_key(r):
    fit = -int(r["fit"]) if (r.get("fit") or "").isdigit() else 0
    d = r.get("deadline") or ""
    return fit, d if re.match(r"\d{4}-\d{2}-\d{2}", d) else "9999", r.get("company", "")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=CSV)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("init"); sp.add_parser("summary"); sp.add_parser("export")
    a = sp.add_parser("add")
    for c in COLS[1:]:
        a.add_argument("--" + c.replace("_", "-"), dest=c)
    sp.add_parser("merge").add_argument("files", nargs="*")
    s = sp.add_parser("set"); s.add_argument("id"); s.add_argument("kv", nargs="+")
    n = sp.add_parser("note"); n.add_argument("id"); n.add_argument("text")
    y = sp.add_parser("applied"); y.add_argument("id"); y.add_argument("--resume", default=""); y.add_argument("--answers", default="")
    sp.add_parser("get").add_argument("id")
    l = sp.add_parser("list"); l.add_argument("--status"); l.add_argument("--cat"); l.add_argument("--min-fit", type=int, default=0)
    d = sp.add_parser("delete"); d.add_argument("id"); d.add_argument("--reason", required=True)
    o = ap.parse_args()
    f_csv, rows = o.file, load(o.file)

    def row():
        r = next((x for x in rows if x["id"] == o.id), None)
        return r or sys.exit(f"no row with id {o.id}")

    if o.cmd == "init":
        if os.path.exists(f_csv):
            sys.exit(f"{f_csv} already exists; not touched")
        save([], f_csv); print("created", f_csv)
    elif o.cmd == "add":
        try: rid, created = upsert(rows, {c: getattr(o, c) for c in COLS[1:] if getattr(o, c) is not None})
        except ValueError as e: sys.exit(str(e))
        save(rows, f_csv); print("added" if created else "updated", rid)
    elif o.cmd == "merge":
        files = [os.path.abspath(f) for f in o.files] or sorted(
            f for f in glob.glob(path("data/additions/*.jsonl")) if os.path.exists(f + ".done"))
        if not files:
            print("nothing to merge (writers create <file>.done when finished, or pass files explicitly)")
        added = updated = 0
        for f in files:
            for line in open(f, encoding="utf-8"):
                if not line.strip():
                    continue
                try:
                    _, created = upsert(rows, json.loads(line))
                    added += created; updated += not created
                except Exception as e:
                    print("skip bad line in", f, e)
        save(rows, f_csv)
        for f in files:   # archive only after the tracker is safely written
            os.makedirs(path("data/additions/merged"), exist_ok=True)
            shutil.move(f, path("data/additions/merged", os.path.basename(f)))
            if os.path.exists(f + ".done"):
                os.remove(f + ".done")
        print(f"merged {len(files)} files: +{added} new, {updated} updated, total {len(rows)}")
    elif o.cmd == "set":
        r = row()
        for kv in o.kv:
            k, _, v = kv.partition("=")
            if k not in COLS[1:]:
                sys.exit(f"unknown field {k!r}")
            r[k] = v
        errs = validate(r)
        if any(e.startswith("bad") for e in errs):
            sys.exit("not saved: " + "; ".join(errs))
        r["updated"] = dt.date.today().isoformat(); save(rows, f_csv)
        print("set", o.id, "WARN " + "; ".join(errs) if errs else "")
    elif o.cmd == "note":
        r = row(); r["notes"] = (r.get("notes", "") + " | " + o.text).strip(" |"); save(rows, f_csv); print("noted", o.id)
    elif o.cmd == "applied":
        r = row()
        r["status"] = "Applied"; r["updated"] = dt.date.today().isoformat()
        r["resume_file"] = o.resume or r.get("resume_file", "")
        save(rows, f_csv); log_submitted(r, r["resume_file"], o.answers); print("applied", o.id)
    elif o.cmd == "delete":
        r = row(); rows.remove(r)
        append("data/deleted.log", json.dumps({**r, "reason": o.reason}, ensure_ascii=False) + "\n")
        save(rows, f_csv); print("deleted", o.id, "(logged)")
    elif o.cmd == "get":
        print(json.dumps(row(), indent=1, ensure_ascii=False))
    elif o.cmd == "list":
        for r in sorted(rows, key=sort_key):
            if o.status and r.get("status") != o.status: continue
            if o.cat and r.get("category") != o.cat: continue
            if o.min_fit and not ((r.get("fit") or "").isdigit() and int(r["fit"]) >= o.min_fit): continue
            print(f"{r['id']:>4} | fit {r.get('fit') or '-'} | {r.get('sponsor_flag') or '?':9} | {r.get('status',''):10} | "
                  f"{r.get('deadline','')[:10]:10} | {r['company'][:22]:22} | {r['role'][:60]}")
    elif o.cmd == "summary":
        print(f"rows: {len(rows)}")
        for col in ("status", "category", "sponsor_flag", "cycle", "lane", "fit"):
            print(f"{col}: " + ", ".join(f"{k or '-'}={v}" for k, v in sorted(Counter(r.get(col) or "" for r in rows).items())))
        for r in sorted(rows, key=lambda r: r.get("deadline") or ""):
            if r.get("status") in ("Applied", "Closed", "Ineligible", "Rejected"): continue
            try: days = (dt.date.fromisoformat((r.get("deadline") or "")[:10]) - dt.date.today()).days
            except ValueError: continue
            if 0 <= days <= 14:
                print(f"  DUE {r['deadline']} #{r['id']} {r['company']} | {r['role']} | {r.get('status')}")
    elif o.cmd == "export":
        os.makedirs(path("data/export"), exist_ok=True)
        no = [r for r in rows if r.get("sponsor_flag") == "NO"]
        rest = [r for r in rows if r.get("sponsor_flag") != "NO"]
        save(sorted(rest, key=sort_key), path("data/export/tracker_sorted.csv"))
        save(sorted(no, key=sort_key), path("data/export/no_sponsor.csv"))
        print(f"exported {len(rest)} + {len(no)} no-sponsor rows to data/export/")


if __name__ == "__main__":
    main()
