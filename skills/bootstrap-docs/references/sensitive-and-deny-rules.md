# Sensitive data, live systems, and deny rules

## Classifying scanner findings

The scanner is deliberately noisy; your job is to read the surrounding code and classify.

| Class | Signals | Action |
|---|---|---|
| Exposed secret | Real-looking key/token/password literal in tracked code or config; private key blocks; credentials embedded in a URL (`user:pass@host`) | Alert user immediately (file:line + kind). Add to 🔒 Restricted. Deny-read the file if it's a config/secret file (not a core source file agents must edit — then flag it instead). |
| Placeholder | `changeme`, `xxx`, `<...>`, `${VAR}`, `your-...`, values in `*.example` / `*.sample` / test fixtures that are obviously fake | Mention in docs as "example config"; no alert. |
| Live-system access | Connection strings, non-localhost hosts, cloud buckets, queue URLs, third-party API base URLs, env vars like `*_URL`, `*_HOST`, `*_DSN` | 🔒 Restricted section; `ask` rules for CLI tools that reach them. |
| Side-effecting code | Scripts/tests/startup code that write to DBs, call paid/external APIs, send email/messages, upload, deploy | Landmine + 🔒 entry; do not run in step 3. |
| Paid API spend | Vendor key env vars (`*_API_KEY` for search/scrape/LLM/etc.), metered API base URLs, retry/concurrency knobs, eval/benchmark/backfill scripts that loop over datasets, response caches that skip key checks | 🔒 entry naming the vendors and every entry point that reaches them (server with `.env`, library call, scripts); `ask` rules for those scripts and for starting the server; landmine for anything that multiplies spend (per-process rate limits × replicas, retries, stealth/premium modes). Don't run in step 3. |

Never print or write a secret value. Refer to it as e.g. "`config.py:42` — hardcoded Postgres password".

## .claude/settings.json format

Project settings live at `<repo>/.claude/settings.json` and are shared with everyone who uses Claude in the repo. Merge with existing content.

```json
{
  "permissions": {
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Edit(./.env)",
      "Edit(./secrets/**)"
    ],
    "ask": [
      "Bash(psql:*)",
      "Bash(kubectl:*)",
      "Bash(aws:*)",
      "Bash(python -m uvicorn:*)",
      "Bash(python -m mypkg.eval.benchmark:*)"
    ]
  }
}
```

- `deny` — tool use is blocked outright. Use for secret-bearing files that agents never need to read (`.env`, key files, credential JSON, secrets dirs).
- `ask` — Claude must get human approval each time. Use for CLIs that reach live systems (`psql`, `mysql`, `mongosh`, `redis-cli`, `kubectl`, `helm`, `aws`, `gcloud`, `az`, `gsutil`), deploy/migration scripts, and any repo script flagged as side-effecting (e.g. `Bash(python scripts/backfill.py:*)`). For paid API spend, also ask before starting the app server (it loads `.env` keys) and before each script that calls a metered API — match how the script is actually invoked (`python -m pkg.eval.x`, `python eval/x.py`, `npm run bench`).
- Don't deny-read source files that agents legitimately need to edit just because they contain a hardcoded secret — that blocks normal work. Instead list them in 🔒 with "contains hardcoded <kind> at line N; don't copy or log it; moving it to an env var is the fix (see Q-NNN)".
- Exclude `.env.example`-style files from deny rules — agents need them to understand config.
- Ask the user to confirm the rules with `/permissions` after writing; rule syntax can evolve between Claude Code versions.

## Limits — say these in the handoff

Deny rules are a guardrail, not a security boundary:
- `Read(...)` deny doesn't stop a shell command like `cat .env` unless Bash is also restricted.
- Secrets in git history remain even after removal from the working tree.
- The real fix for an exposed secret is: rotate it, move it to a secret manager/env var, and purge from history if needed. That's the owning team's call — flag it, don't do it.
