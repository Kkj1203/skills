---
name: challenge-mr
description: Challenges a GitLab merge request or local branch to surface what implementations commonly miss — idempotency, retries, race conditions, partial failure, timeouts, migrations, backward compatibility, failure-path tests and similar — raising only the concerns that apply to the change, each backed by file:line evidence. Works on someone else's MR (drafts review comments, posts only after human approval) and as a self-review of your own changes (interactive, nothing posted). Use when someone says "challenge this MR", "review MR !123", "self-review my changes", "what am I missing", "poke holes in this", or asks for a critical review before merging.
---

# challenge-mr

An adversarial review. It doesn't check style or formatting — linters and humans do that. It asks the questions a senior engineer asks before a change reaches production: *what happens when this runs twice, fails halfway, runs concurrently, or meets old data?*

## Rules

- **Only relevant challenges.** Every challenge must apply to *this* change. If a concern doesn't apply, don't raise it.
- **Evidence or drop it.** Each challenge needs `file:line`, the quoted code, why it applies, and a suggested fix. If you can't point to the code, drop the challenge or turn it into an explicit question.
- **Repo rules win.** Read the repo's CLAUDE.md (conventions, landmines, 🔒 Restricted) and `docs/OPEN_QUESTIONS.md` first. A documented convention overrides generic advice.
- **Fewer, better.** At most 10 implementation challenges, ranked by severity. Say how many lower-severity ones you left out. Spec gaps (step 3b) are not capped — show every Missing, Partial and Wrong.
- **Never** approve, merge, resolve threads, push code, or post anything without the human's explicit approval.

## Step 1 — Pick the mode and get the change

| Mode | When | Change source |
|---|---|---|
| **Challenge an MR** | The user names an MR (`!123`, a URL) that isn't theirs, or asks for a review to post | `glab mr view <iid>` and `glab mr diff <iid>`; check out read-only if you need full files |
| **Self-review** | The user wants to check their own work, with or without an MR yet | `git diff <base>...HEAD` (ask for the base if unclear; default the default branch) plus uncommitted changes |

If glab isn't set up, point to the `glab-setup` skill. Use the MR title, description and linked issue as the **intent** of the change.

**Find the spec.** Look in this order and stop at the first hit:
1. A spec path or ticket the user gives.
2. Issues linked from the MR or referenced in commit messages (`#123`, `Closes #45`) — read them with `glab issue view <n>`.
3. A ticket key in the MR title, branch or commits (e.g. `ABC-123`) — read it with an available issue-tracker tool (e.g. a Jira connector). If none is available, ask the user to paste the requirements.
4. A spec file in the repo matching the branch or feature (`docs/`, `specs/`, `docs/proposals/`).

If you find none, ask once. If there is no spec, say so and skip step 3b — don't invent requirements from the code.

## Step 2 — Classify the change

List what the change touches. These decide which catalog sections apply:
API endpoint · DB write · schema migration · message/queue consumer or producer · external/paid API call · scheduled job · cache · auth/permissions · file or network I/O · config/feature flag · concurrency (threads, async, locks) · public contract (schema, API, event shape) · tests only · docs only.

## Step 3 — Challenge

Read [references/challenge-catalog.md](references/challenge-catalog.md). Run only the sections whose "applies when" matches step 2. For each candidate, read the full surrounding code, not just the diff — the guard you think is missing may already exist.

For a large diff, run one fresh subagent per relevant section group, each given the diff, the intent and the matching catalog sections, so findings stay independent.

## Step 3b — Check against the spec

Skip this step if step 1 found no spec. Otherwise, in a fresh subagent (so it isn't biased by the step 3 findings), list each requirement and acceptance criterion from the spec, then check the change against it:
- **Missing** — a requirement with no implementation.
- **Partial** — implemented for some cases only (e.g. the happy path, one user type, one region).
- **Wrong** — implemented, but behaves differently from what the spec says.
- **Untested** — an acceptance criterion with no test that would fail if it broke.
- **Unasked** — behaviour the spec doesn't ask for (scope creep). Raise it as a ❔ Question, not a defect.

Quote the spec line behind every spec challenge. Number them `S-1`, `S-2`… and keep them separate from the `C-` challenges: a change can pass every implementation check and still build the wrong thing.

## Step 4 — Verify

Before showing anything, check each challenge once more against the code:
- Is the evidence real (the line exists and does what you claim)?
- Is it already handled elsewhere (a caller, a decorator, a DB constraint, the framework)?
- Does a repo convention or an OPEN_QUESTIONS answer already decide it?

Drop what fails. Mark what you can't settle as **Question**, not as a finding.

## Step 5 — Present

Each challenge, in Simplified Technical English:

```
### C-1 · 🔴 Critical · Idempotency
**Challenge:** What happens if this webhook is delivered twice?
**Evidence:** `orders/handler.py:42` — inserts a payment row with no dedupe key:
    db.insert(Payment(order_id=evt.order_id, amount=evt.amount))
**Why it applies:** the provider retries on timeout (at-least-once delivery).
**Suggested fix:** store `evt.id` with a unique constraint; skip if it exists.
```

Severity: 🔴 **Critical** (data loss/corruption, security, money, outage) · 🟠 **Required** (wrong behaviour in a realistic case) · 🟡 **Consider** (robustness or maintainability) · ❔ **Question** (needs the author's context).

A spec challenge uses the same shape, with **Spec:** (the quoted requirement) in place of **Why it applies:**, and the type (Missing / Partial / Wrong / Untested / Unasked) after the severity.

Show two sections, `## Implementation` (C-) and `## Spec` (S-, or "No spec found — not checked"). Don't merge or re-rank across them. End with a one-line summary: count per severity in each section, and the single most important challenge.

## Step 6a — Challenge an MR: draft, approve, post

1. Show all challenges as a **draft**. Nothing is posted yet.
2. Ask the human, one challenge per question: **Post** / **Edit** / **Drop**. Offer "Post all remaining" once they've seen them.
3. Post only the approved ones:
   - Inline: a line-anchored discussion on the MR via `glab api` (POST to the MR's `discussions` endpoint with a `position` built from the MR's `diff_refs` — `base_sha`, `start_sha`, `head_sha` — plus `new_path`/`new_line`, or `old_path`/`old_line` for removed lines). Check `glab api --help` for the project placeholder your glab version supports.
   - One summary note on the MR: counts per severity and the top challenge.
4. Confirm what was posted, with the MR URL. Never approve or merge.

## Step 6b — Self-review: challenge the author

Go through the challenges one at a time, highest severity first. For each, the author picks:
- **Fix now** — make the change only after they say so, then re-check that challenge.
- **Not needed because…** — require a concrete reason ("the queue is exactly-once: see `infra/queue.tf:12`"). Push back once on a vague reason.
- **Later** — note it.

Finish with a summary the author can paste into the MR description:

```
## Self-review (challenge-mr)
Fixed: C-1 idempotency key, C-3 timeout on vendor call
Not needed: C-2 race on counter — single-writer worker (`worker.py:8`)
Later: C-4 failure-path test for refund
```

If an answer reveals a durable repo fact (a convention, a landmine), offer to add it to CLAUDE.md.
