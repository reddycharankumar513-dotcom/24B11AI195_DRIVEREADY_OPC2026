# BEKERY order assistant (Day 9)

This project connects the Day 8 sales/marketing/owner-approval team to Telegram,
Google Sheets, a local CSV fallback, and Gmail invoice delivery. Customer email is
required and is saved as the `email` column and used as the invoice recipient.
The Google Sheet columns, in order, are:

`name, email, item, qty, date, eggless, total`

The sample menu is plum cake (Rs 500), chocolate cake (Rs 650), and cupcake
(Rs 80). `/menu` lists the prices. Every order still requires approval by the
configured owner before it is saved or invoiced.

## Local setup

1. Create a Telegram bot with BotFather and keep its token private.
2. Create a Google Sheet with the seven headings above in row 1. Create a Google
   Cloud service account with Sheets API access, download its JSON key as
   `credentials.json` into this folder, and share the Sheet with that service
   account's email as an Editor. Do not commit the JSON key.
3. Create a Google App Password for the Gmail account used to send invoices.
   Keep it private; it is not the normal Gmail password.
4. Copy `.env.example` to `.env` and set your own Groq API key, Telegram bot
   token, owner chat ID (use `/myid`), Sheet ID, Gmail address, and App Password.
   Never paste these credentials into chat or commit `.env`.
5. In PowerShell, from this folder:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe bot.py
   ```

6. Open the bot in Telegram, send `/start`, then `/menu`. Have a classmate send a
   complete order (name, email, item, quantity, pickup date, and eggless/regular).
   Confirm the owner receives the approval buttons, approve it, and check the
   Sheet row and the customer's email inbox.

If row 1 of the Sheet is blank, the bot writes the expected headings. If the
headings differ, it logs the mismatch and saves the approved order to
`data/orders.csv` instead of appending to the wrong columns.

## Five local sign-off tests

Run the five offline tests without API calls:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

These cover a customer price question, incomplete/missing-email orders, an
approved order and invoice, a declined order, and an owner marketing request.
The separate Day 8 integration tests can be run from `..\DAY8` after installing
that folder's `requirements.txt`.

## Deliberate Sheets failure test

With the service account and Sheet working, temporarily remove the service
account's Editor access to the Sheet. Approve a test order. The append will fail,
the approved order should still appear in `data/orders.csv`, and `team.log` will
include `Sheets failed; saved to CSV instead` with the Google API exception.
Restore Editor access immediately and verify the Sheet is writable again. Do not
use a real customer's order for this test.

## GitHub safety check

The local `.gitignore` excludes `.env`, `env`, `credentials.json`, `team.log`,
`.venv/`, and `data/`. Before pushing, verify the staged files:

```powershell
git status --short
git ls-files -- .env env credentials.json team.log
```

The second command must print nothing. Do not add credentials or actual order
records to GitHub.
