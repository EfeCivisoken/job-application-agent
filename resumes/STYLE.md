# Resume style (enforced by scripts/style_lint.py and scripts/build_resume.py)

A person reads the page in a few seconds and a parser reads it too. Both must succeed.

**Page.** US Letter, exactly 1 page, at least 88% full, 10–11 pt (never below 10). One column. No icons, tables, photos or text boxes.
Name centred, then one contact line. Links and city are your choice; leave out your street address.

**Sections.** Education first, Skills last; between them Experience, Projects, Leadership & Awards as you need.

**Entries.** One header line: **Organisation**, *title* ... Location | `Mon YYYY – Mon YYYY` or `Present`.
Projects have `YYYY` or `YYYY – Present` and no title. Each Experience and Project entry has 1–4 bullets.

**Bullets.**
- Start with a past-tense verb (the list is in style_lint.py; add yours). No verb twice in one entry, at most twice on the page.
- One claim per bullet, ending with a period, 1–2 printed lines, no last line under 10% of the width.
- Each has a number or a named technology or method. Numbers come only from profile/facts.yml.

**Lines** (Leadership, Skills). `**Label:** item, item`. No period at the end.

**No vanity metrics.** Test counts, commit counts and lines of code say nothing. Use outcomes: users, time saved, error reduced,
money raised, scale of data.

**No filler.** leveraged, spearheaded, utilized, robust, cutting-edge, seamless, innovative, passionate, dynamic, synergy,
results-driven, detail-oriented, team player, various, numerous, cross-functional, state-of-the-art, world-class, "responsible for".

**File name for employers:** `First_Last_Resume.pdf`. Never "final", "v3", "tailored" or a company name.
