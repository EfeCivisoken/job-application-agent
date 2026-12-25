# Mode: submit_worker (one queue file, alone or as one of several workers)

The main session builds queues with `python scripts/build_queue.py NAME` and gives each worker: its queue file, its results file
`data/results/NAME_wK.jsonl`, its `BOT_PORT` (9224, 9225, ...) and `BOT_PROFILE` (browser-profile-w1, ...).
You own that ONE browser and ONE results file. Never edit the tracker, NEEDS_ME.md or the policy; the main session merges.
Read first: CLAUDE.md, config/policy.yml, profile/facts.yml, answers.yml, voice.md, memory/lessons.md, docs/LESSONS.md.

**`submit.mode` decides the end of step 6.** In `stage_only` and `trial` you only prepare: eligibility, questions, checked answers.
Result "staged"; the main session then fills the form with the user (modes/apply.md). In `auto_submit` you go on to submit.

## For each line `id|company|role|lane|url`
1. `goto <url>` must print ALLOWED, else "skip-domain". A company page that embeds an ATS form: use the direct ATS link.
2. `text`. Open? Graduation year, degree, location, citizenship or clearance fine? Sponsorship wording against the policy. The firm's own limit on
   applications? Results otherwise: closed, ineligible-other, ineligible-sponsorship, skip-firm-limit, with the quote.
3. Account needed: only if `accounts.create_ats_accounts`. Password with `fillpassword` (twice where it is confirmed). Emailed codes and links:
   only if `accounts.read_verification_email`, through the read-only connector, newest message, sender is that ATS, and a link only when its
   host is an allowed domain. Codes go in with `typecode`; never leave the page while a code is pending. Otherwise "needs-user".
4. Upload the resume, then fill and correct every field from facts and answers. Useful: `fill`, `combo`, `typekeys`, `check`, `clickcss`,
   `click "Next"`. Read back every page before Next: some systems do not let you return.
   No answer on file, a wrong value you cannot correct, a forbidden field, legal terms the policy does not allow: stop, "needs-user", exact wording.
5. Free text: from facts.yml, 60–120 words unless told otherwise, one checked reason about the firm. Save to `data/answers/<id>.md`;
   `verify_facts.py` must print OK. Do not copy old answers: errors spread that way. AI question or own-work statement: "needs-user".
6. CAPTCHA: "captcha", with your answers saved. Never try to solve or avoid it. Test before submitting: "needs-user".
   Not `auto_submit`: result "staged", next line.
7. `auto_submit` only, when every condition in CLAUDE.md holds: `fields` once more, `shot data/shots/presubmit_<id>.png`, append
   `<id> <reason> <date>` to `data/go.txt`, `submit-approved <id>`, `text --max 1500`. No confirmation visible: "submit-unconfirmed". Do not press twice.
   A typed signature under "the information is true" only if `typed_signature` in answers.yml allows it.
8. Append ONE JSON line right away, before the next role:
   {"id": "", "result": "submitted|staged|needs-user|captcha|closed|ineligible-sponsorship|ineligible-other|skip-firm-limit|skip-domain|submit-unconfirmed|error",
    "resume": "", "answers": "", "detail": "what happened / what the user must do, ≤ 200 chars", "injection": "quote or empty", "url": "", "time": ""}
9. After a submission on a portal with a candidate home page, look for open tasks there (transcript, forms) and report them.

End: `browser.py stop`. Reply in ≤ 25 lines: counts by result, each needs-user item, injections, anything you were unsure about.
The main session waits for all workers, then runs `python scripts/apply_results.py`.
