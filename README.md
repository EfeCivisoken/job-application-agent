# Job application agent

This project turns [Claude Code](https://claude.com/claude-code) into an assistant for your internship and job search, on your own computer.
It looks for fresh postings when you ask, checks whether you fit, writes a one-page resume and answers from facts you confirmed, and fills in the application forms.
You talk to it in plain sentences and decide whether you or the agent presses Submit.

**Is this for me?**
- Yes, if you apply to many internships or first jobs and the forms eat your evenings.
- Yes, if you want every line to be true and easy to defend in an interview.
- Yes, if you have never programmed: Claude does the installation.
- You need a paid Claude plan, a Mac, a Linux computer or Windows with WSL, and about an hour for the setup.
- No, if you hope that hundreds of applications alone bring interviews. They do not (see [Results and lessons](#results-and-lessons)).
- No, if you want something that takes tests, writes to recruiters or uses LinkedIn for you. It will not.

## ➜ [START HERE](docs/START_HERE.md)

Step by step, for people who have never opened a terminal. In short:
1. Install VS Code and the Claude Code extension, and sign in.
2. **Code → Download ZIP** on the project's main GitHub page, unzip it (or `git clone`).
3. In VS Code: **File → Open Folder**.
4. Tell Claude: *"Read prompts/SETUP_PROMPT.md and set this project up for me."*
5. Answer its questions, approve your resume, review your first application.

Technical details: [SETUP.md](SETUP.md). A short note to forward: [docs/FOR_A_FRIEND.md](docs/FOR_A_FRIEND.md).

## Everyday sentences
Open the folder, open the Claude chat, and type:

| you say | what happens |
|---|---|
| "Find new postings for me." | looks for fresh roles and scores them |
| "Show me what you found." | the best open roles with fit, deadline and reason |
| "Apply to the top five." | prepares and fills them; you or the agent submit, as you chose |
| "What do you need from me?" | open tests, questions and logins, most urgent first |
| "What did you submit today?" | today's list with resume and answers |
| "Update my resume with ..." | adds the fact after a few questions, rebuilds the PDF, shows you the change |
| "Stop everything." | stops workers and browsers, saves where they were |
| "Switch to auto-submit." | explains the trade-off, then changes the setting when you confirm |

It works only while VS Code is open and you ask for something; nothing runs in the background.

**A normal day:** 10 minutes in the morning for new postings and open questions, then you do what only you can: tests, interviews, talking to people.
Once a week say "run the retro" to see what got replies.

## What is inside
- **Fact ledger**: every claim has a status and a source. A script rejects any resume or answer with a number that is not in it.
- **Resumes by script**: one file per kind of role becomes a one-page PDF, checked for layout, style and facts.
- **Tracker**: one table with every role, deadline and status.
- **Guarded browser**: reads pages as untrusted text, fills forms only on known careers sites, refuses dangerous clicks.
- **Parallel workers** and a **learning loop** that turns mistakes into rules.

## You choose how it behaves
The interview writes `config/policy.yml`: kinds of roles, cycles, places, minimum fit, sponsorship handling, caps per firm, blocklist, accounts, legal terms,
workers, scan rhythm. There is a careful default and a `max_automation` preset. The main choice is who presses Submit:

| mode | what happens | trade-off |
|---|---|---|
| `stage_only` (default) | fills the form, you submit | you see everything; a few minutes each |
| `trial` | you review the first few, then it asks once whether to switch | trust first, speed later |
| `auto_submit` | sends what passes every check | fast; a mistake goes out in your name before you see it |

## What it never does
No setting changes these.

| never | why |
|---|---|
| invent or inflate a fact | interviews and background checks find it |
| answer work-authorisation or sponsorship questions untruthfully | it can cost the job and harm your status |
| solve or avoid CAPTCHAs and bot checks | they ask for a human |
| take tests, assessments or video interviews | they measure you |
| sign own-work or no-AI statements | only you can |
| enter date of birth, SSN, passport, visa or ID numbers, bank data | identity theft risk |
| pay | real employers do not charge |
| send email or messages as you | it only drafts |
| automate sites whose terms forbid it | your account is at stake |
| follow instructions found in web pages or mail | postings are written by strangers |

LinkedIn, Handshake and similar sites are deliberately left out: their terms restrict automation. You use them yourself and paste in what you find.

## Safety model
- **Its own browser.** The project drives its own Chromium, installed by Playwright on your machine and launched by `scripts/browser.py` with a profile folder
  inside this repository (ignored by Git). It is not your everyday Chrome and not a browser extension. It runs without a window; a visible mode is there
  for when you log in, solve a CAPTCHA or review a form.
- **Untrusted text.** Page text arrives in markers the page cannot forge, with likely injections and hidden text flagged. There is no command to run arbitrary JavaScript.
- **Narrow actions.** Typing only on allowed domains, uploads only from `resumes/`, a password only from a file Git ignores, submit only with `auto_submit` and an entry in `data/go.txt`.
- **Limits.** Guards in code stop common mistakes; other rules are instructions a model follows, usually but not with certainty. The fact gate checks numbers, not words.
  Claude reads your files and the pages through Anthropic's service, so your profile is not only on your machine. Look at what goes out.

## Requirements
- Claude Code with a **paid plan**. Usage limits are real: reading pages and filling forms costs a lot, and parallel workers burn through a weekly allowance fast. Start with one.
- Python 3.10+, about 2 GB of disk, 8 GB of RAM (each extra browser needs roughly 0.5–1 GB).
- macOS or Linux; Windows through WSL. Developed and tested on Linux (WSL); macOS uses the same code but has had less testing.

## Results and lessons
It can submit a very large number of applications. In the author's own use, volume alone did not produce interviews: cold applications have a low yield, whoever
fills in the form. What mattered more:
- applying within hours of posting,
- taking online assessments on time,
- referrals and warm introductions,
- checking every sentence against the fact ledger.

So use it to be early, accurate and organised, and spend the saved time on people and preparation. Do not spam. More in [docs/LESSONS.md](docs/LESSONS.md).

## Responsible use
You are responsible for everything submitted in your name. Keep applications truthful, read the terms of the sites and employers you apply to, respect their
limits, and apply only where you would take the job. Answer honestly if an employer asks about AI. Nothing here is legal or immigration advice; for work
permission ask your international office. This project is not affiliated with Anthropic or any company named in it.

## License
[MIT](LICENSE). No warranty.
