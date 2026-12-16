---
name: bootstrap-docs
description: Makes a code repository "agent-ready" by exploring it and producing a root CLAUDE.md, folder-level CLAUDE.md files where needed, an organised docs/ folder, .claude/settings.json deny rules for secrets and live systems, and docs/OPEN_QUESTIONS.md listing everything that could not be verified from the code. Works on legacy repos nobody fully understands and on new repos. Use this whenever someone wants to document a repo for Claude or AI agents, set up or improve a CLAUDE.md, onboard a repo, "make this repo work better with Claude", reorganise existing repo docs, or audit a repo for hardcoded secrets before agents work in it — even if they don't say "bootstrap".
---

# bootstrap-docs

Turn a repository into one where an agent (or a new developer) can work safely and productively, **without assuming the person running this skill knows the repo.** You do the discovery and writing; humans only confirm and answer questions.

## Core principles

These matter more than any individual step — when a situation isn't covered below, reason from them.

1. **Never present a guess as fact.** Every claim is either verified (from code you read or a command you ran), inferred (🔍), or unknown (❓ → becomes a question). A confident wrong doc is worse than no doc, because agents will act on it.
2. **Document what is expensive or impossible to rediscover from the code.** Don't list every file or restate what a function signature already says — that goes stale and wastes context. Do capture commands, intent, boundaries, rules, and landmines.
3. **Root CLAUDE.md is loaded into every session, so every line costs.** It's a short index plus rules (target 80–150 lines, hard cap 200). Depth lives in `docs/` and is linked.
4. **Secrets never get copied anywhere.** Not into docs, not into questions, not into your chat summary. Record *location and kind* only.
5. **Don't run repo code that might touch live systems.** Reading is free; executing is a decision.
6. **The team owns the docs.** You propose structure and changes to existing docs; a human approves before you move or rewrite what they wrote.

## Confidence labels

Use these consistently in everything you write:

- *(no mark)* — verified from code you read
- ✅ — verified by running it (used on commands, so readers know it actually works)
- 🔍 — inferred; likely but unconfirmed. Risky 🔍 items also get an OPEN_QUESTIONS entry
- ❓ — unknown; never written as a statement in docs, only as a question (`see Q-012`)

## Writing style — Simplified Technical English (STE)

Write every doc you produce in STE (ASD-STE100 principles), so docs across repos read the same way and leave no room for misreading — by agents or people. The core rules:

- **One idea per sentence.** Max 20 words for instructions, 25 for descriptions.
- **Instructions use the imperative**, one action each: "Run the tests from the package directory." — not "You might want to consider running…".
- **Active voice.** "`config.py` loads `.env` at import." — not "`.env` is loaded…".
- **One word, one meaning.** Pick one term per concept and keep it everywhere (don't mix "item" / "SKU" / "product" for the same thing). Write the term exactly as the code spells it.
- **Simple, common words.** "use", not "leverage"; "start", not "spin up"; "stop", not "kill". No idioms, no slang.
- **No hedging.** Uncertainty goes in a 🔍 mark or an OPEN_QUESTIONS entry, never in "probably" / "should" / "mostly".
- **Short paragraphs** (≤3 sentences), lists for anything with more than two parts, tables for comparisons.
- **Keep articles and verbs** ("Set the flag to 0", not "Set flag 0"); terse is good, telegraphic is not.

Scope: all new text you write, and every edit you make to existing docs. Don't silently rewrite the team's existing prose into STE. If it's far off, list a STE rewrite as a proposed change at the step 5 checkpoint.

**Keep STE cheap.** It's a writing habit, not a compliance process. Write in STE the first time. Don't run STE linters or check words against the STE dictionary. Don't do separate rewrite passes or count words. Don't add STE checks to the step 8 self-check. When a rule gets in the way of clarity (a code identifier, a quoted error message, a precise technical term), clarity wins.

## Doc types and where they live

| Type | Answers | Lives in | Source |
|---|---|---|---|
| Commands | How do I install, run, test (one test too), lint, build? | Root CLAUDE.md; folder CLAUDE.md where a module differs | Code (manifests, Makefile, CI); ✅ when run |
| Repo map | What owns what? Where do I start for X? | Root CLAUDE.md (top level only); folder CLAUDE.md for detail | Code |
| Conventions | How should new code be written here? | Root (global) / folder (local), always under a "⚠️ Requires human review" note until a human reviews and commits them | Infer; humans pick when patterns compete |
| Glossary | Which one term do we use for each concept? | `docs/glossary.md` | Code names (classes, fields, log events) + docs |
| Landmines | What breaks unexpectedly? What must never be touched? | Root CLAUDE.md + nearest folder CLAUDE.md | Mostly humans; you flag suspects |
| Restricted | Secrets, live systems, side-effecting code | Root CLAUDE.md 🔒 section + `.claude/settings.json` | Scan + review |
| Architecture | Components, data flow, external systems | `docs/architecture.md` (+ `docs/architecture/` for deep flows) | Mixed |
| Open questions | What couldn't be verified | `docs/OPEN_QUESTIONS.md` | Generated |

Always produce the types above. Keep the glossary short: 10–30 domain terms, one line each, with the code's own spelling as the term and synonyms marked "don't use". It's the anchor for STE's "one word, one meaning" rule. Skip generic programming words. ADRs (`docs/adr/`), business rules and how-tos are later additions — create them only if the repo already has material for them or the user asks; otherwise mention them in the handoff.

Default layout (adapt to the repo; don't create empty folders):

```
CLAUDE.md                 # index + rules, loaded every session
<folder>/CLAUDE.md        # only where a folder has its own commands/conventions/landmines
docs/
  architecture.md         # one-page overview, links deeper
  architecture/           # deeper flow/design docs (existing ones usually land here)
  glossary.md             # one term per concept, code spelling
  reports/                # point-in-time reports, kept for history, never cited as current truth
  operations/             # runbooks, if not kept beside their subject (e.g. k8s/README.md)
  OPEN_QUESTIONS.md
.claude/settings.json     # deny/ask rules
```

Classifying an existing doc:
- How the system works *now* (flows, algorithms, scoring) → `docs/architecture/`.
- A decision and its reasoning → ADR candidate (`docs/adr/`).
- Results of an analysis at a point in time (report, review, benchmark) → `docs/reports/`.
- Ideas or plans not yet built → `docs/proposals/` or link-only, clearly labelled as not implemented.
- Ops/deploy instructions → beside the infra files, or `docs/operations/`.
- Human-facing README → stays where it is.

When a doc is stale, don't silently fix it during a move — note what's stale in the proposal, fix only what you can verify, and raise a question for the rest.

## Workflow

Steps 0–4 are read-only. Nothing in the repo changes before the checkpoint in step 5.

### Step 0 — Pre-flight

Build a quick repo profile:
- Language(s), package/build tooling, frameworks, size (files, LOC by language).
- Git history present? If yes, note age (first commit), recent activity, and top contributors per top-level folder (`git shortlog -sn -- <dir>`) — these become "who likely knows" hints later. If no `.git`, say so; you'll lose those signals.
- Existing agent/human docs: `CLAUDE.md`, `AGENTS.md`, `.cursorrules`, `README*`, `docs/`, other `*.md`, `.claude/settings.json`.
- Legacy signals: very old first commit, outdated runtimes/frameworks (Python 2, Java ≤8, AngularJS…), few or no tests, large files, many TODO/FIXME/HACK.

**Has this repo been bootstrapped before?** If `docs/OPEN_QUESTIONS.md` exists, a previous run already did discovery — redoing it wastes time and risks overwriting answers the team gave. Read its status line and open entries, and check what changed since it was last updated (`git log --since=<date> --stat`, if git is available). Then:

| Situation | What to do |
|---|---|
| 🔴 questions still open | Don't re-bootstrap. Tell the user the status (counts, 🔴 titles grouped by area and likely owner). Ask whether they can answer any: if yes, switch to the `grill` skill with source `docs/OPEN_QUESTIONS.md`, answers into CLAUDE.md/docs, stop when no 🔴 remain. If not, tell them who to take each area's questions to. |
| No 🔴 open, little code change | The repo is done. Say so; offer `grill` for remaining 🟡/🟢 questions. |
| Significant code changed since (new folders, entry points, deps, config) | **Refresh**: rerun steps 2–4 only for the changed areas, update docs, append new questions with fresh numbers, then route to `grill` as above. |
| User explicitly asks for a full re-run | Do it, but keep answered content and existing question numbers — treat existing docs as the team's (improve mode). |

Otherwise, choose a mode and tell the user which and why:
- **fresh** — no meaningful docs exist.
- **improve** — docs or a CLAUDE.md exist; respect and build on them.
- **legacy** — legacy signals dominate; expect more ❓, focus on landmines and safe-change guidance. (Can combine with improve.)

### Step 1 — Inventory existing docs

Read every existing doc. For each, record in a working table:
- path, size, **type** (see "Doc types" above), and audience (agents, humans, ops)
- **freshness**: spot-check that files, functions, classes, config keys, env vars and commands it mentions still exist. Mark *current*, *stale* (cite what's wrong), or *unclear*.
- proposed action: **keep in place** (e.g. `k8s/README.md` beside the manifests it describes), **move**, **merge**, **link only**, or **archive** (point-in-time reports, superseded designs).

READMEs are for humans — leave them where they are; link to them from CLAUDE.md rather than duplicating.

### Step 2 — Explore the code

Map the repo for the repo map and architecture:
- Entry points (main modules, API servers, CLIs, workers, scheduled jobs).
- What each top-level folder/package owns, in one line each.
- Data flow through the system; external systems it talks to (DBs, queues, APIs, storage, LLM providers).
- Config: where it's loaded, which env vars are read (the scan script below lists them).
- Tests: framework, layout, fixtures, what's mocked vs real.

For larger repos, fan out read-only exploration across folders in parallel subagents and merge their findings.

### Step 2b — Sensitive data & live-systems scan

Don't grep for secrets yourself — matching lines would put secret values into the conversation and transcript. Run the bundled scanner instead (stdlib Python, read-only, stays inside the repo, prints redacted findings only). Besides secret candidates it lists connection strings, external hosts and every env var the code reads — reuse those for the docs:

```bash
python3 <this-skill-dir>/scripts/scan_sensitive.py <repo-root>
```

Then review its findings by reading surrounding code, and add anything it missed. Classify each finding:
- **Exposed secret** — a real-looking credential committed to the repo.
- **Placeholder / example** — `changeme`, `<your-key>`, `.env.example` values. Note but don't alarm.
- **Live-system access** — connection strings, production-looking hosts, buckets, queues, third-party APIs.
- **Side-effecting code** — scripts, tests, or startup hooks that write to DBs, call external APIs, send messages, or deploy.
- **Paid API spend** — anything that calls a metered third-party API (search, scraping, LLM, geocoding, SMS…): the vendor keys, the clients, and every entry point that reaches them — starting the server with a populated `.env`, the library entry, eval/benchmark/backfill scripts. The risk is cost, not data, and it's easy to miss because nothing looks "live".

What to do with them (details and settings format in `references/sensitive-and-deny-rules.md`):
- **Exposed secrets → tell the user immediately**, as the first block of your next message, separately from docs work: file:line and kind, never the value, and that the owning team should rotate it. It's a security incident, not a docs to-do. Nothing goes above it — every other caveat or status note comes after.
- Everything sensitive → goes into CLAUDE.md's **🔒 Restricted** section and into proposed `.claude/settings.json` deny/ask rules.
- Commands that would touch live systems are **not run** in step 3.

### Step 3 — Commands

Derive install / run / test (whole suite **and** a single test) / lint / format / typecheck / build / migrate commands from package manifests, Makefile, task runners, Dockerfile, docker-compose, CI config.

Running them gives ✅, but executes repo code — so **ask the user before running anything**, list exactly what you'd run, and skip anything step 2b flagged as live-system or side-effecting. If the user declines or you can't ask (non-interactive run), don't run them: mark 🔍 and note the source ("from `.gitlab-ci.yml`"). Note required services (DB, Redis…) and env vars per command.

### Step 4 — Conventions & landmines

**Conventions** — infer from patterns that repeat across the codebase: layering, naming, error handling, logging, config access, typing, test style, how new endpoints/modules are added. Where several competing patterns exist (common in legacy), don't pick one yourself — write a question: "Which is the pattern for new code?"

**Landmines** — things that would surprise an agent making a reasonable change:
- import-time side effects, global/mutable state, singletons, monkey-patching
- hardcoded values (IDs, hosts, thresholds, file paths), magic numbers with business meaning
- swallowed exceptions, broad `except`, silent fallbacks
- code that looks dead but may be reached dynamically (string-based imports, feature flags, reflection, registries)
- ordering dependencies, migrations, caches that must be invalidated, files that are generated (don't hand-edit)
- TODO/FIXME/HACK/XXX with real risk
- areas with no tests

Confirmed-from-code landmines go in docs as fact; suspected ones as 🔍 plus a question.

### Step 5 — Propose the layout ⏸ CHECKPOINT

Present a proposal and **stop for approval** (if the user pre-approved in their request, note that and continue). Collect approval as **separate decisions**, so one "approve" can't silently cover everything: (a) layout and doc moves, (b) `.claude/settings.json` rules, (c) running commands from step 3. Ask each as its own yes/no (e.g. one `AskUserQuestion` with three questions); if the reply only covers some, ask about the rest before acting on them.

1. Target tree: root CLAUDE.md, which folders get their own CLAUDE.md (only where a folder has its own commands, conventions, or landmines — e.g. a service in a monorepo), and `docs/` structure. Start from the default layout above; adapt it to what the repo actually has.
2. Per existing doc: keep / move (from → to) / merge / link / archive, with a one-line reason.
3. New docs to write.
4. Proposed `.claude/settings.json` deny and ask rules, with one-line reasons — these change how agents can work, so they need explicit approval.
5. Count of open questions by priority.

### Step 6 — Write

- Root `CLAUDE.md` from `references/claude-md-template.md`. In **improve** mode, edit the existing one — preserve the team's content and voice, fix what's stale, add missing sections; don't replace it wholesale.
- Folder-level CLAUDE.md files (≤60 lines each): only local commands, conventions, landmines — no repeating the root.
- `docs/architecture.md` (one page: components, data flow, external systems, a link to deeper docs). Prefer linking to an existing good flow doc over rewriting it.
- Approved moves: use `git mv` if it's a git repo. Then grep the whole repo for the old filenames/paths and fix every link (READMEs, other docs, code comments).
- `.claude/settings.json`: merge into any existing file — never drop existing rules.

### Step 7 — Open questions

Write `docs/OPEN_QUESTIONS.md` using `references/open-questions-format.md`. Every ❓ and every risky 🔍 gets an entry with evidence (`file:line`), your best guess, why it matters, and who likely knows. Prioritise ruthlessly: 🔴 only for safety/correctness.

### Step 8 — Self-check

Before handing off, verify your own output:
- Every path, file, command, env var, and module named in the docs exists (grep/ls it). Fix or remove anything that doesn't.
- Every `Q-NNN` referenced in docs exists in OPEN_QUESTIONS, and vice versa nothing orphaned.
- Root CLAUDE.md ≤200 lines; folder ones ≤60.
- No secret values anywhere in what you wrote (re-run the scanner on the docs you created).
- Moved docs: no broken links left.
- Smoke test: imagine a fresh agent with only CLAUDE.md asked to "add a small feature to <main module> and run its tests". Can it find where to work, how to test, and what not to touch? Patch gaps.

### Step 9 — Hand off

Give the user a summary they can paste into a merge request. The 🔐 Security section is always the first block of the reply, with no preamble or caveat above it; put every other note (blocked writes, skipped steps) after it:

```
## 🔐 Security (act on these separately)
<exposed secrets: file:line + kind, never values — or "None found">

## What changed
<new files, moved files, edited files>

## Deny/ask rules added
<rules + reasons>

## Open questions
<N 🔴 / N 🟡 / N 🟢>
🔴 titles grouped by area, each group with its likely owner, e.g.
- verification/ (scoring owner): Q-001 <title>, Q-002 <title>
- k8s/ (platform team): Q-005 <title>

## Next step
Run the `grill` skill with the module owners on docs/OPEN_QUESTIONS.md (🔴 first).
The repo counts as done when no 🔴 questions remain and the self-check passes.
```

If the person running this knows the repo, offer to start `grill` with them now.

## Reference files

- `references/claude-md-template.md` — root CLAUDE.md template. Read in step 6.
- `references/sensitive-and-deny-rules.md` — classifying findings, settings.json deny/ask format, limits of deny rules. Read in steps 2b and 6.
- `references/open-questions-format.md` — OPEN_QUESTIONS.md format and priority rules. Read in step 7.
- `scripts/scan_sensitive.py` — redacted secrets / connection-string / env-var scanner. Run in step 2b and step 8.
