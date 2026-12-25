# Mode: evaluate

## Fit 1–5 (a judgement, not a formula)
`scripts/score.py` gives a first guess from the title. Look at every row it puts at 4 or 5, and any row you are about to apply to:
1. **Lane**: position in `search.lanes`.
2. **Eligibility**: graduation window, degree, location, sponsorship wording.
3. **Match**: how many of the main requirements are evidenced in facts.yml (not "could learn").
4. **Upside**: the user's priorities, pay, chance of a return offer.
5. **Odds**: competition; a referral or an invitation raises them.
5 = apply today and tailor · 4 = apply today · 3 = apply with the lane resume · 2 = only if the user asks · 1 = skip.
Write one integer and one line naming the deciding factor. An invitation to apply starts at 4.

## Sponsorship flag (only matters when `apply.needs_sponsorship` is true)
- SPONSORS: the posting says so, or public records show the firm does it regularly. LIKELY: a few cases. STEM-ONLY: only for STEM degrees.
  NO: the posting refuses now or in future. UNKNOWN: silent.
- Quote the wording in `sponsor_evidence`. "Must be authorised to work" alone is not a refusal. Public US sources: the USCIS H-1B Employer
  Data Hub and the Department of Labor disclosure data.
- The rules for student work permission differ by category and country. For the user's own case they ask their international office; you never
  give legal advice.

## Legitimacy
Posted over 90 days ago, no apply button, evergreen posting, or an unofficial domain: note "legit:check".
Chat-app interviews, fees, ID numbers up front, look-alike domains: status Ineligible, note "SCAM?".
