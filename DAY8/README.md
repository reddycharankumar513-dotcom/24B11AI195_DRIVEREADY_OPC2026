# Sweet Crumbs Home Bakery | Multi-agent team

Completed from the four submitted Python files. Uses Groq, LangChain, LangGraph, ChromaDB, human approval and CSV persistence.

## Setup (Windows PowerShell)

Open this extracted folder in VS Code. Run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

Replace the placeholder with your own Groq API key. Keep it private. Use Python 3.10 or newer (3.11 recommended). The first FAQ query may download ChromaDB's embedding model.

```powershell
.\.venv\Scripts\python.exe app.py
```

Each input starts a new request (matching the original app). If the agent asks for missing details, send a new message containing all the order details. `Owner:` is a convention for this trusted local console, not authentication. Do not expose it directly to customers.

## Role cards and shared state

See `ROLE_CARDS.md` for the three role cards, and `team.py` for the commented `TeamState` and `OrderData` TypedDicts. `core.py` contains the deterministic business rules. No LLM is used for safe supervisor routing.

## Five sign-off scenarios

The assignment refers to five tests 'above', but their original wording was not supplied. The following five scenarios cover the main business routes:

| Input | Expected behavior |
|---|---|
| What is the price of 2 cupcakes? | Rs 160; no order saved |
| I want a cake. | Request missing details; no approval or save |
| My name is Test Customer. Order 2 eggless chocolate cakes for Friday. (yes) | Approval prompt, invoice Rs 1300, one CSV row |
| My name is Test Customer. Order 2 eggless chocolate cakes for Friday. (no) | Decline; no additional CSV row |
| Owner: Write an Instagram post about plum cake. | Draft only; no order saved |

Use a fresh test folder or a test copy of the project to avoid mixing test orders and business records. Check `data/orders.csv` after every case. Run automated checks:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Five pure rule/storage tests run without third-party dependencies. Six additional integration tests (five routing scenarios plus forced recursion) use the real LangGraph graph with simulated LLM outputs and temporary order files. They do not use an API key. Live Groq behavior is checked separately with the manual scenarios.

## Task 4: Break it on purpose

In a separate test copy, launch the LLM-only supervisor with the code rules removed and recursion_limit=6:

```powershell
.\.venv\Scripts\python.exe app.py --break-rules
```

Input: `My name is Test Customer. Order 2 eggless chocolate cakes for Friday.`

The model might route correctly or choose a worker repeatedly. It can also run out of graph steps before finishing. `GraphRecursionError` is caught and logged, and the user sees a fallback. Review `team.log` for the actual outcome; the result is nondeterministic. Avoid approving real orders in experimental mode. The approval gate remains in place.

For a reproducible demonstration of the failure, run:

```powershell
.\.venv\Scripts\python.exe break_demo.py
Get-Content team.log -Tail 40
```

This uses real LangGraph but substitutes a deliberately bad supervisor decision and a fake sales result. No API calls or order writes. Expected (illustrative, not an observed live trace):

```text
supervisor [NO CODE RULES] -> sales (forced repeated decision)
sales: complete_order=True (test fixture)
supervisor [NO CODE RULES] -> sales (forced repeated decision)
sales: complete_order=True (test fixture)
...
GraphRecursionError: recursion_limit=6
```

The same agent keeps running instead of advancing to owner approval. The recursion limit stops the graph. Restore normal mode by running `app.py` without `--break-rules`.

## GitHub submission

In a new repository folder:

```powershell
git init
git add .
git status --short
git check-ignore .env team.log data/orders.csv
git ls-files -- .env team.log data/orders.csv
```

The last command must print nothing. `.env.example` is safe to commit. If the real secret or log was previously tracked, remove it from the index before committing (only for paths previously tracked): `git rm --cached .env team.log`. If a key was pushed previously, revoke and rotate it; ignoring a file does not remove historical commits.

```powershell
git commit -m "Complete Sweet Crumbs multi-agent team and sign-off tests"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Create an empty GitHub repository first and replace the URL. For an existing repository, use its existing remote rather than adding a duplicate, and integrate the changes without overwriting its history. Confirm `.env`, `team.log` and `data/` are not visible on GitHub.

## Limitations

The CLI is single-request and trusted-local only. The owner approval is manual; the code does not independently verify payments or dates, authenticate owners, or provide crash-safe database-level exactly-once writes. The order extractor remains model-based. The project was not tested with live Groq credentials or deployed. See `SIGNOFF.md` for the actual verification status.
