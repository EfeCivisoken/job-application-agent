# Setup (technical reference)

Not technical? Use [docs/START_HERE.md](docs/START_HERE.md): Claude does all of this for you.

You need: a computer with macOS or Linux (on Windows use [WSL](https://learn.microsoft.com/windows/wsl/install) and work inside it), Python 3.10 or
newer, Git, VS Code with the Claude Code extension (or Claude Code in a terminal) and a paid Claude plan, about 2 GB of free disk, 8 GB of RAM or more.

## 1. Install (in the project folder)
```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
```
On Windows without WSL the venv's Python is `.venv\Scripts\python.exe` instead of `.venv/bin/python`, and the browser helper is not supported.
On Debian/Ubuntu/WSL, if the first line fails: `sudo apt install python3-venv`. If Chromium does not start because of missing libraries:
`sudo .venv/bin/python -m playwright install-deps chromium`.

**Font (optional).** The resume uses Calibri or its free twin Carlito, and falls back to Liberation Sans or Arial. Ubuntu/WSL:
`sudo apt install fonts-crosextra-carlito`. macOS with Microsoft Office has Calibri. The layout adjusts itself to the font.

## 2. The browser
The agent drives **its own Chromium**. Playwright installs it on your machine and `scripts/browser.py` starts it. It is not your everyday Chrome and
not a browser extension, and it cannot see your tabs, passwords or logins. Its profile (cookies of the job sites), downloads and screenshots stay inside this folder
(`browser-profile*/`, `data/downloads/`, `data/shots/`), all ignored by Git. To keep them elsewhere set `BOT_BASE=/some/folder`.
It runs without a window. `browser.py start --show` opens a visible one, for when you review a form, log in, or solve a CAPTCHA yourself.

## 3. Check
```
.venv/bin/python scripts/doctor.py --install
```
It prints PASS or FAIL with the fix for each point, and builds the resume of an invented person (`resumes/out/example.pdf`). Without `--install` it also checks your
profile. More checks for developers: `scripts/policy.py check`, `scripts/verify_facts.py --selftest`, `scripts/browser.py selftest`,
`scripts/tracker.py --file data/tracker.example.csv summary`.

## 4. Interview
Tell Claude Code in this folder: "Read prompts/SETUP_PROMPT.md and set this project up for me." It installs, asks about you, reads the resume you drop into `inbox/`, builds the
fact ledger, and writes your settings and resumes. Plan 45–60 minutes; progress is saved in `config/setup_state.yml`, so "continue the setup" picks it up again.

## Your settings
Everything you choose is in `config/policy.yml`. Ask the agent to change it, or run `scripts/policy.py set apply.min_fit=4`.
`config/policy.example.yml` explains each line. The fixed floor in CLAUDE.md is not in there because it cannot be switched off.

## The ATS password (only if you allow accounts)
Create it yourself, not in the chat. Use a password you use nowhere else:
```
mkdir -p .secrets && chmod 700 .secrets
nano .secrets/ats_password        # one line, save, close
chmod 600 .secrets/ats_password
```

## Keep it private
Your facts, answers, tracker, resumes and passwords are listed in `.gitignore`. Your name and goal are in `profile/me.md`, also ignored;
CLAUDE.md itself stays without personal details.

Never publish your working copy or upload the folder. To share the project, share the original repository.

Back up `profile/`, `config/policy.yml`, `resumes/`, `data/` and `memory/` somewhere private: Git does not do it for you.

## Problems
- "no browser on port 9223": `scripts/browser.py start`. Stuck: `scripts/browser.py stop`, then start again.
- "REFUSED": a guard did its job. Read the reason; do not work around it.
- OVERFLOW or UNDERFILL when building: cut or add a line in the lane file.
