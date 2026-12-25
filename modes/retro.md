# Mode: retro

**Every session:** for each surprise, failure or correction `python scripts/lessons.py reflect --tag <TAG> --what "..." --evidence "..."
--rule "do X" --scope <global|lane:x|ats:x>` (`--user` when the user said it), then `lessons.py curate`. A lesson that helped: `hit L###`; misled: `miss L###`.

**Weekly, or every 25 applications:**
1. Mail pass (modes/gmail.md); every reply into `memory/outcomes.tsv` (format in scripts/retro_join.py).
2. `python scripts/retro_join.py`: fix unmatched replies and check weak matches. `python scripts/retro_tables.py`: tables.
3. Read them honestly. Silence is the normal case; under ~20 applications per group a difference is noise. If fit 5 does no better than fit 3, say so.
4. Tell the user in ≤ 10 lines: what got replies, what did not, open tests, one proposed change. Changes to scoring, policy or resumes need their OK.
5. If nothing comes back, the answer is rarely more volume: look at speed, missed tests, referrals and the resume.
