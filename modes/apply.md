# Mode: apply (together with the user; used for stage_only and trial)

Before: a tracker row that passes the policy, an official URL, a built resume.
Forms do not survive closing the page, so prepare everything first and then do one application at a time in a visible window.

**Prepare (no user needed)**
1. `browser.py start`, `goto <url>`: must print ALLOWED. `text`: still open? degree, graduation year and sponsorship wording fine?
2. `openapply`, `fields`: note every question. Draft free text from facts.yml in the user's voice, inside the stated limit, save it to
   `data/answers/<id>.md`, run `python scripts/verify_facts.py data/answers/<id>.md`.
   "Why us": one specific, checked reason about the firm plus one matching fact. Company numbers fail the fact gate: say it without them.
3. Cover letter only if required: 200–300 words, `python scripts/cover_pdf.py data/answers/<id>_letter.md`.
4. Questions without an answer on file go to `NEEDS_ME.md`. Login needed: say so there too.

**Fill (user present)**
5. `browser.py stop`, then `start --show`. The user logs in or solves a CAPTCHA themself if one appears.
6. Upload the resume first, then correct every field the site filled from it. Address fields by label (`fill "@First name" ...`): numbers shift.
7. Run `fields` again. Read back every value, self-identification included. `shot data/shots/staged_<id>.png`.
8. Stop. `tracker.py set <id> status=Staged`. Tell the user what is filled, what you were unsure about, and that Submit is theirs.
9. After they submitted and you see the confirmation page: `tracker.py applied <id> --resume <path> --answers data/answers/<id>.md`.
   In trial mode, if they approved it as filled: `policy.py trial-approve <id>`. If they changed something, reflect on it.
   After `trial_n` approvals ask once about switching (`policy.py trial-finish auto|stage`).
