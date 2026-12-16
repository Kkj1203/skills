# Root CLAUDE.md template

Fill every section from evidence. Delete a section only if it genuinely doesn't apply (say so in the handoff). Target 80–150 lines; hard cap 200. Prefer terse bullets over prose. Link to `docs/` for depth.

```markdown
# <repo-name>

<One or two sentences: what this service/library does, for whom, and where it sits in the wider system.>

## Commands
| Task | Command | Notes |
|---|---|---|
| Install | `...` ✅/🔍 | runtime version, package manager |
| Run locally | `...` | required services / env vars |
| Test (all) | `...` | |
| Test (one) | `...` | e.g. `pytest tests/test_x.py::test_y` |
| Lint / format / typecheck | `...` | |
| Build / migrate | `...` | |

## Repo map
- `dir/` — what it owns (one line). Start here for <common task>.
- ...
Entry points: `...`

## Architecture
<3–6 bullets: main flow, key components, external systems.> Details: [docs/architecture.md](docs/architecture.md)

## Conventions
> ⚠️ **Requires human review.** These conventions are inferred from code patterns and are not yet confirmed by the team. A human must review each rule. Remove this note only after the review is done and the reviewed file is committed to the repo.

- <rule> — <why, if known>
- ...

## ⚠️ Landmines
- `path/file.py:LINE` — <what surprises you and what to do instead>
- ...

## 🔒 Restricted — ask before reading, never write
These contain credentials or reach live systems. Get explicit human approval before reading these files or running commands against these systems. Never modify them, never copy their values into code, docs, logs, or chat.
- `path` — <kind: e.g. hardcoded DB password / prod API host>
- `<system>` — <how it's reached; e.g. `psql` via `DATABASE_URL`>
Enforced (partially) by `.claude/settings.json`.

## Working under uncertainty
- Before changing an area, check docs/OPEN_QUESTIONS.md for 🔴 questions about it. If one applies, ask a human instead of assuming.
- If you discover something you can't verify, add a question there (next free Q-number) rather than guessing in code or docs.
- If you learn something durable about this repo (a command, a rule, a landmine), update this file in the same change.

## Docs
- [docs/architecture.md](docs/architecture.md) — overview
- [docs/glossary.md](docs/glossary.md) — the one term to use for each concept
- <other docs, one line each>
- [docs/OPEN_QUESTIONS.md](docs/OPEN_QUESTIONS.md) — unresolved; N 🔴
```

## Folder-level CLAUDE.md (≤60 lines)

```markdown
# <folder>/ — <one-line purpose>

## Commands (if different from root)
## Conventions (local only)
> ⚠️ **Requires human review.** (Same note as the root file. Remove it only after review and commit.)
## ⚠️ Landmines (local only)
See root CLAUDE.md for everything else.
```
