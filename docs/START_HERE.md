# Start here

For everyone, also if you have never opened a terminal. Do one step at a time and compare with "You should see". Keep this page open in your web browser. It takes about 20 minutes (Windows: 40), then about 45 minutes of questions.

**You need:** a computer with about 2 GB of free space, your current resume as a PDF, and a paid Claude plan (Pro or higher). The free plan does not include Claude Code.

- On a **Mac**: go to [Part A](#part-a-mac).
- On **Windows**: do [Part B](#part-b-windows) first.

## Part A. Mac

1. Open <https://code.visualstudio.com>, download VS Code for Mac and open the downloaded file.
   *You should see* an app called "Visual Studio Code" (if you see a ZIP file, double-click it first). Drag it into Applications and open it from there.
2. In VS Code click the **Extensions** icon in the bar on the left (four small squares).
   *You should see* a search box at the top.
3. Type `Claude Code`. Choose the one published by **Anthropic** and click **Install**.
   *You should see* a new Claude icon (a small star shape) in the bar on the left, or the words **Claude Code** at the bottom right.
4. Click that icon (or those words) and sign in with your Claude account.
   *You should see* your web browser open, and after you agree, a chat box in VS Code.
5. On GitHub, go to the project's **main page** (click `job-application-agent` at the top of this page; the button is not on this one). Click the green **Code** button, then **Download ZIP**.
   *You should see* a new item called `job-application-agent-main` in Downloads. (If you know Git: `git clone` works as well.)
6. If it is a ZIP file, double-click it. Safari often unpacks it for you; then there is only a folder and you go on.
   *You should see* a folder called `job-application-agent-main`.
7. Drag that folder into your home folder or another place where it can stay. Not iCloud, Dropbox or Google Drive: it will hold personal data.
8. In VS Code choose **File → Open Folder...**, select the project folder and click **Open**.
   *You should see* a list of files on the left, with `README.md` and `CLAUDE.md` directly in it. If you see only one folder there, open that one instead.
9. VS Code asks "Do you trust the authors of the files in this folder?". Click **Yes, I trust the authors**.
10. Go on with [Part C](#part-c-let-claude-do-the-rest).

If your Mac asks to install "command line developer tools" at any point, click **Install** and wait until it is done.

## Part B. Windows

The browser helper, which opens job pages and fills in forms, needs **WSL**: a small Linux inside Windows, made by Microsoft and free. Windows 10 (recent) or 11.

1. Click Start, type `PowerShell`, right-click **Windows PowerShell** and choose **Run as administrator**. Click **Yes**.
   *You should see* a window with a blinking cursor.
2. Type `wsl --install` and press Enter.
   *You should see* download messages, at the end a request to restart.
3. Restart the computer.
4. Open **Ubuntu** from the Start menu, unless its window opens by itself. It asks for a new user name and a password. While you type the password nothing appears; that is normal. Remember it.
   *You should see* a line that ends with `$`.
5. Install VS Code from <https://code.visualstudio.com> (the normal Windows version) and open it.
6. Click the **Extensions** icon on the left, type `WSL`, choose the one by **Microsoft** and click **Install**.
7. Press `F1`, type `WSL: Connect to WSL` and press Enter.
   *You should see* a new window with **WSL: Ubuntu** in the bottom left corner. Always work in this window.
8. In this window click **Extensions**, type `Claude Code`, choose the one by **Anthropic** and click **Install** (or **Install in WSL: Ubuntu**).
9. Click the Claude icon in the bar on the left (or **Claude Code** at the bottom right) and sign in.
   *You should see* a chat box.
10. On GitHub, go to the project's **main page** (click `job-application-agent` at the top of this page; the button is not on this one). Click the green **Code** button, then **Download ZIP**.
    Then in Downloads right-click the file and choose **Extract All**.
11. Open the File Explorer. In the list on the left click **Linux → Ubuntu → home →** *your user name*. Copy the extracted folder `job-application-agent-main` there.
12. In the VS Code window with "WSL: Ubuntu" choose **File → Open Folder...**. A small list opens at the top instead of the usual window:
    click `job-application-agent-main`, then **OK**. Answer **Yes, I trust the authors** to the trust question.
    *You should see* files on the left, with `README.md` directly in the list. If you see only one folder there, open that one instead.
13. Go on with [Part C](#part-c-let-claude-do-the-rest).

**WSL is too much?** You can open the folder in normal VS Code for Windows with the Claude Code extension. Then you can still build your fact list, look for postings, score and track them, and write
answers, and you fill in the forms yourself. The browser helper is not supported there, and resume PDFs may or may not work: nobody has tested it.

## Part C. Let Claude do the rest

1. Click the Claude icon in the bar on the left (or **Claude Code** at the bottom right) to open the chat.
2. Copy this sentence into the box and press Enter:

   > Read prompts/SETUP_PROMPT.md and set this project up for me.

   *You should see* Claude reading files and telling you what comes next.
3. Claude asks for permission before it runs a command or changes a file. Read the line and click **Yes** if it fits what Claude just explained.
4. Claude installs what is missing and checks it.
   *You should see* a list with PASS on the lines. WARN is only a note; Claude deals with FAIL.
5. When Claude asks for your resume, drag the PDF into the `inbox` folder in the file list on the left.
6. Answer the questions. "I don't know" is fine. Do not round numbers up.
   *You should see* Claude repeat what it understood. Correct it when it is wrong.
7. Open the finished resume and read every line. VS Code cannot show a PDF: right-click the file in the list on the left, choose
   **Reveal in Finder** (Mac) or **Reveal in File Explorer** (Windows), and double-click it there.
8. Say: `Look at 10 companies and prepare the best 3 for me.`
   *You should see* a short list, and later a separate browser window with a filled form. Check it. If all is right, you click Submit.

You can stop at any time. Next time open the same folder and write `continue the setup`, or later `start a session`.

## If you see this

In all cases you can also copy the message into the chat and write "please fix this".

| what you see | what it means | what to do |
|---|---|---|
| `wsl --install` shows only a help text, or an error about "virtualization" | WSL is partly there, or a setting of the computer is off | Help text: type `wsl --install -d Ubuntu`. Virtualization: ask someone who knows computers to turn it on in the BIOS/UEFI settings. |
| `python: command not found`, or Python is older than 3.10 | Python is missing or old | Mac: install it from <https://www.python.org/downloads/>, close and reopen VS Code. Windows/WSL: open **Terminal → New Terminal**, paste `sudo apt update && sudo apt install -y python3 python3-venv`, press Enter, type your Ubuntu password. |
| `No module named venv` or `pip`, `ensurepip is not available` | a part of Python is missing (WSL, Linux) | The same `sudo apt` command as above. |
| `playwright install` fails or stops | the browser download was interrupted | Check the internet connection, leave a VPN or a strict school network, and write "try installing the browser again". |
| "Allow this command?" or a similar question | normal: Claude asks before it acts | Read it. Yes if it fits what Claude explained; otherwise No, and ask why. |
| `Chromium does not start`, `error while loading shared libraries` | system parts are missing (WSL, Linux) | In **Terminal → New Terminal** in the project: `sudo .venv/bin/python -m playwright install-deps chromium`. On a Mac: write "run the doctor script and fix what fails". |
| "Usage limit reached" | your Claude plan's allowance is used up for now | Wait until the time shown. Everything is saved. Then write "continue". Use one worker and smaller batches. |
| "Too many requests", "429", "unusual activity" | a job site finds you too fast | Leave that site alone until tomorrow. Do not try again and again. |
| "I'm not a robot", pictures to click | a CAPTCHA, which only a human may solve | Write "open the window for me", solve it yourself, then write "go on". |
