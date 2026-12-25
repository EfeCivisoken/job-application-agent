# Lessons this project starts with

General lessons about the process, the tools and applicant tracking systems (ATS). Your own go to `memory/lessons.md`.

## What moves results
- Apply within hours of posting. Old postings are often filled, or the interview slots are.
- An invitation to a test is worth more than many new applications. Put it at the top of the list with deadline and minutes, the moment it arrives.
- A referral or a warm introduction beats a cold application. Ask before the role opens where you can.
- Low-fit applications cost time and allowance and do not come back as interviews. Leave them out of the queue.
- A few best-fit roles per firm. Many at once look careless.

## Truth
- Copying old answers spreads old mistakes. Write each answer from the fact ledger.
- A checker that knows a number exists does not know what it belongs to. Two true numbers in one sentence can make a false one.
- A project that was only tested must never sound like one that was in real use.
- Write the ledger's own correction next to a wrong value (RETIRED), so that it does not return.
- A yes/no question without a fact on file is not answered by common sense. Ask.

## Forms
- Upload the resume first, then correct what the parser filled in. It is often wrong on dates, degrees and employers.
- Field numbers shift after an upload or a dropdown. Address fields by label and list them again before submitting.
- Read back every page before "Next". Some systems save the self-identification page and do not reopen it.
- Read the linked policies before ticking "I agree". A no-AI statement, an arbitration clause or a liability release may sit one link deeper.
- Some employers' terms ban automated access. Read them before the first upload; then leave that site to the user.
- Job pages can load the sponsorship or eligibility line late. Read again after some seconds.
- "How did you hear about us": the company website or a job board. Never a referral that did not happen.
- Programmes titled "Associate" at banks are usually for graduate degrees; undergraduates look for "Analyst".
- "Authorised to work now", "authorised for any employer without restriction" and "need sponsorship now or in future" are three different questions.

## ATS behaviour
- **Greenhouse** may email a security code after the first Submit. Stay on the page, enter it, submit again, check the confirmation.
- **Workday** wants an account per company, hides the real button under an overlay, and parses resumes badly. Its candidate home holds tasks
  (a transcript, a form) that never arrive as a clear email and can block an application for weeks. Look there after submitting and weekly.
- **SmartRecruiters** hides fields in shadow DOM: use `aria`, `typekeys`.
- **iCIMS** and some **Taleo** forms sit in an iframe: `BOT_FRAME`, `ffields`, `ffill`. Some Taleo iframes need real keystrokes.
- **SuccessFactors** opens a dropdown behind "Apply"; the manual option is the plain form.
- **Phenom**: the file input is hidden behind a button and setting it directly can freeze the page; `upload` uses the native file chooser.
- **UKG** has no file input in the page: `uploadbtn`. **Dayforce** has a disabled "Submit" label in front of the real button.
- **Oracle** can hold a sent application as "unconfirmed" until it is confirmed on a second page.
- **ADP** does not reopen the self-identification step. Check it before "Next".
- Lever and Ashby forms are single pages and quick, but may show a CAPTCHA. That one is the user's.

## Running it
- One writer for the tracker. Workers write their own result files, one line after every role. Merge only finished files.
- Never remove duplicates by URL without its query string: job ids often live there. Same title with another URL is another role.
- A merge must never move an application back from Applied to To apply.
- Limit browsers by memory, checked before each start. One browser too many can take the whole machine down, and a visible window costs more.
- Save state after every step. Anything only in the chat is lost when the session ends.
- Read pages only through `browser.py`. If it cannot do something, extend it with a narrow command instead of going around it.
