---
name: grill
description: Runs a structured, relentless interview with a human expert to turn uncertainty into specific, recorded answers — one question at a time, with evidence and a best guess, pushing back on vague answers until they're actionable, and writing each answer into the right place immediately. Use this whenever there's a list of open questions to resolve with someone who knows (especially docs/OPEN_QUESTIONS.md from the bootstrap-docs skill), when someone says "grill me", "interview me", "ask me questions about this", "stress-test my plan/design/PRD", when they want to capture tribal knowledge from a module owner before it's lost, or when an agent is blocked on several decisions that only a human owner can make (unclear requirements, business rules, ownership). Don't use it for a single clarifying question — just ask that directly.
---

# grill

An interview technique: you ask, the human answers, you push until the answer is specific enough to act on, and you record it where it belongs. The technique is the same for every use; what changes is **where questions come from, where answers go, and when to stop.**

## Rule zero — a human must answer

Grill only works with a real human answering. If you can't reach one — you're a subagent, running in the background, or `AskUserQuestion` isn't available — **don't answer the questions yourself, and don't record guesses as answers.** Instead, prepare the question list (see "Normalise the source") and return it to whoever invoked you, so a human can be asked later.

## Invoked by another skill or agent

A caller (bootstrap-docs, a planning agent, a review agent) can pass any of these:

| Input | Example |
|---|---|
| Question source | `docs/OPEN_QUESTIONS.md`, a plan file, a list in the prompt |
| Answer destination | the docs, the plan's "Decisions" section, a file path |
| Stop condition | "no 🔴 left", "all items resolved", "15 minutes" |
| Expert's areas and time budget | "owns `resolution/`, has 10 min" |

Skip any setup question the caller already answered. When you finish, return the result to the caller in this shape, as well as showing the summary to the human:

```
answered:  [id: one-line answer + where recorded]
partial:   [id: what's known]
reassigned:[id → who]
flagged:   [id: warning written where]
skipped:   [id]
approved_changes: [id: change the human approved but nobody has made yet]
remaining: [ids]
files_changed: [paths]
```

## Setup — pin down the three inputs

| Input | Docs preset (default when `docs/OPEN_QUESTIONS.md` exists or bootstrap-docs sent you here) | Plan/design preset | Knowledge-capture preset | Otherwise |
|---|---|---|---|---|
| **Question source** | `docs/OPEN_QUESTIONS.md` | The plan/PRD/design the user points to — you generate questions from it | A module/folder the expert owns — you generate questions from its code | Ask the user what we're resolving |
| **Answer destination** | CLAUDE.md / folder CLAUDE.md / docs/ (see Docs preset below) | Edits to the plan doc itself, plus a "Decisions" section | That folder's CLAUDE.md (create it if needed) | Ask |
| **Stop condition** | No 🔴 questions left for this person's areas | Every branch of the plan resolved, or user calls it | Time budget used, or the module's landmines and conventions are covered | Ask |

State the three inputs back to the user in one short message and confirm before starting. Also ask:
- **Who are they and what do they know?** (role, which areas/modules). Filter the questions to those areas — don't waste an expert's time on questions outside their knowledge. When the source has areas (OPEN_QUESTIONS entries do), build the choices from it, with counts per area — e.g. `resolution/ — 2 🔴 1 🟡`, `k8s/ — 1 🔴` — rather than inventing groupings.
- **How much time do they have?** Plan roughly 1–2 minutes per question. Frame this as a recommendation, not just a question: **highest priority first, and resolve the rest over several short sessions.** On large lists the top-priority items alone can be many, and one marathon session wears the expert out and produces vaguer answers. Show the numbers so they can choose — e.g. "8 🔴 in your areas ≈ 15 min (recommended for today); all 23 ≈ 45 min" — and make the top-priority-only option the first, recommended choice. If even those exceed the budget, take the ones blocking the most active work first and say which are left for the next session.

### Normalise the source

If the source isn't already a list of entries with these fields, convert it first (a chat list, issue comments, a review thread, a plan):

- **id** — stable, e.g. `G-01` (keep the source's own ids if it has them)
- **question** — one question, answerable in a sentence
- **evidence** — what you found, with `file:line` where possible
- **best guess** — your hypothesis, so most answers become yes/no
- **priority** — 🔴 safety/correctness · 🟡 quality · 🟢 nice to know

Then run the same loop on that list. This is also the list you return under rule zero.

## First question — the primary development branch

When you grill inside a git repo, ask this question first, before the rest of the list. It applies to every preset and when another skill invokes you. Agents need it to branch, rebase and open merge requests, and the remote's default branch is often not where feature work is merged (for example `main` is the default, but MRs target `develop`).

1. **Check first.** If the root CLAUDE.md already names the primary development branch, skip this question and don't count it.
2. **Gather evidence:**
   - `git symbolic-ref --short refs/remotes/origin/HEAD` — the remote's default branch
   - `git for-each-ref --sort=-committerdate --count=10 --format='%(refname:short) %(committerdate:relative)' refs/remotes` — recently active branches
   - merge commits on the candidates (`git log --merges --oneline -20 <branch>`) — where feature branches land
   Use the result as your best guess.
3. **Ask** with `AskUserQuestion`: offer the best guess first, then the other real candidates (`develop`, `main`, `master` — only branches that exist), plus **Skip**. If they mention release or hotfix branches, follow up once: which branch do feature MRs target, and which branch is released to production?
4. **Record it immediately** in the root CLAUDE.md, in a `## Branches` section directly after `## Commands` (create the section; if there's no root CLAUDE.md, create one with only the title and this section). Write it in STE:

   ```markdown
   ## Branches
   - Primary development branch: `develop`. Create feature branches from `develop` and open merge requests against `develop`.
   - Release branch: `main`. Do not commit to `main` directly.
   ```

   Include the release line only if the human named one.

If no human can answer (rule zero), put this question first in the returned list as `G-00`, priority 🔴, with your evidence and best guess. If the expert doesn't know, mark it Reassigned like any other question. Count it in the summary like any other question.

## The loop

For each question, highest priority first — except when one question's answer changes what another means: ask that one first (e.g. "is `eval/` maintained?" before "is this bug in `eval/` worth fixing?").

1. **Check the code first.** If the question can be answered by reading code, config, or history, do that instead of asking — the expert's time is the scarce resource. Only ask what genuinely needs a human.
2. **Ask one question at a time**, with just enough context:
   - the question, in one sentence
   - what you found (file:line evidence, briefly)
   - your best guess

   One question per `AskUserQuestion` call — including follow-ups on the same question; never bundle two. Make answering cheap:
   - When there's a best guess, offer "Yes, that's right" / "No — <the main alternative>".
   - Every option must map to one concrete action an agent would take ("agents may delete it" / "leave it alone"), never an option that itself asks a question.
   - Always offer **Skip** and **Flag it, remove** alongside the content options. They can still type something else.
3. **Judge the answer. Is it specific enough that an agent could act on it?**
   Vague signals: "probably", "I think", "should be", "mostly", "it depends", "not sure but". When you see them, push once or twice with a sharper follow-up that names the decision:
   - "Probably not used" → "So is it safe to delete, or should agents leave it alone?"
   - "Depends on the client" → "Which clients, and where in the code is that decided?"
   - "We usually do X" → "Should new code always do X, or are there cases where Y is right?"
   Explain briefly why you're pushing if it helps ("agents will act on this literally"). After two follow-ups, stop pushing — record what you have as partially answered.
4. **Cross-check against evidence.** If the answer contradicts what the code shows, say so neutrally and show the evidence. Either the code is wrong (record a landmine/bug) or the answer needs refining — both are valuable.
5. **Record it immediately**, before the next question — sessions get interrupted and an answer only in chat is lost. Write it to the destination, then update the source. Use the outcome table below.
6. **Capture follow-ups.** If an answer raises a new question, add it to the source with a new id rather than chasing it now — unless it's 🔴 and they're the right person.

Keep your messages short. The expert should spend their time thinking about answers, not reading your prose.

### Outcomes

Every question ends in exactly one of these:

| Outcome | When | Record |
|---|---|---|
| **Answered** | Specific, actionable answer | Write it as a plain statement in the destination; remove the question from the source |
| **Partially answered** | Still vague after two follow-ups | Keep it; `Status: Partially answered — <what's known>`; update the best guess |
| **Reassigned** | "I don't know" — a good answer | Keep it; `Status: Reassign — <who>` |
| **Flagged** | Real risk, but no decision now ("flag it, remove") | Write a short ⚑ warning where agents will see it (nearest CLAUDE.md or the plan); remove the question |
| **Skipped** | They chose not to answer now | Keep it; `Status: Open — skipped <date>` |
| **Approved change** | They approve a fix or change, but it isn't made in this session | Record the rule/fact as Answered, and also list the change under approved changes in the summary/result so it isn't lost |

### Writing answers

Write every recorded answer in Simplified Technical English (STE), so agents read it one way only:
- One idea per sentence. Max 20 words for instructions, 25 for descriptions.
- Instructions use the imperative and active voice: "Leave the hook in place." — not "The hook should probably be left…".
- One term per concept, spelled as the code spells it. Simple, common words; no idioms.
- No hedging. Uncertainty becomes a Partially answered status, never "probably" or "mostly" in the doc.

Keep it cheap: write in STE the first time. No linters, no word counts, no rewrite passes. When a rule hurts clarity (code names, quoted errors), clarity wins.

## Ending

Stop when the stop condition is met, the time budget is used, or the user says so. Then show:

```
## Grill summary — <who>, <date>
Answered: N · Partially: N · Reassigned: N · Flagged: N · Skipped: N
Approved changes (not yet made): <list>
New questions added: N
Remaining: <count, by priority if the source has priorities>
Files changed: <list>
```

If high-priority questions remain, say who should be grilled next and on which ones. If another skill or agent invoked you, also return the structured result above. Then apply the closing steps of the preset you used.

## Docs preset

Used when resolving `docs/OPEN_QUESTIONS.md` produced by bootstrap-docs.

**Order:** priority first, but scan for dependencies between entries before starting (same area, one about scope/ownership and one about a specific fix) and ask the scoping one first — see the loop above.

**Pacing:** OPEN_QUESTIONS is meant to shrink over several sessions, not in one. At the end, if questions remain, suggest a next session: who, which areas, roughly how long.

**Where answers go** — by the question's Type:

| Type | Destination |
|---|---|
| Commands | Commands table in root or folder CLAUDE.md |
| Repo map, Conventions, Landmine | Matching section of the nearest CLAUDE.md (folder one if the area has it, else root) |
| Restricted | 🔒 section of root CLAUDE.md; propose any new `.claude/settings.json` deny/ask rule and get approval before writing it |
| Architecture | `docs/architecture.md` or the relevant `docs/architecture/` file |
| Glossary, Business rule | `docs/glossary.md` / `docs/business-rules.md` (create if needed) |

**How to record:**
- Write the answer as a plain statement in the destination doc — not as Q&A — in Simplified Technical English (see "Writing answers" above). If a 🔍 claim is now confirmed, remove the 🔍. If the answer corrects a claim, fix it everywhere it appears (grep).
- Remove any `(see Q-NNN)` references to the answered question.
- Delete the entry from OPEN_QUESTIONS.md. Never reuse its number.
- Update the status line counts and date at the top of OPEN_QUESTIONS.md.

**Done** for a repo = no 🔴 left in OPEN_QUESTIONS.md. Say so explicitly when it happens.

**Closing steps.** Grill answers only the questions that someone wrote down; it can't catch claims in the docs that are wrong but were never questioned. Tell the user:

- **Review the generated docs carefully, and spread it over time.** Don't do it in one sitting: plan a few short passes over several days, and read the docs while doing real work in the repo, where wrong claims show up.
- **Give the Conventions section the most attention.** Conventions are inferred from patterns in the code, not verified. Agents follow them literally in every new change, so one wrong convention spreads to every new file. Confirm each bullet, or correct it. Then remove the "⚠️ Requires human review" note and commit the reviewed file. Until that commit, the conventions count as unreviewed.
- Then check the Landmines and 🔒 Restricted sections. Confirm the warnings are real, and that nothing dangerous is missing.
- When you find something wrong, fix it in the doc directly, or add an OPEN_QUESTIONS entry if it needs someone else.

## Plan/design preset

Used for "grill me on this plan/PRD/design". You generate the questions: walk the plan's decision tree, resolving dependencies in order (don't ask about the API shape before the data model it depends on). Look for unstated assumptions, missing failure modes, scope ambiguity, conflicts with existing code, and decisions with no stated reason. Record each resolved decision in the plan document under a "Decisions" section with the reasoning, and update the plan body where the answer changes it.

## Knowledge-capture preset

Used for "capture what <owner> knows about <module>" before it's lost. You generate the questions from the module's code: read it first, then ask only what the code can't tell you — why things are the way they are, what breaks unexpectedly, what must never change, which pattern new code should follow, what looks dead but isn't. Record answers in that folder's CLAUDE.md (Conventions, Landmines, Commands; ≤60 lines — link to `docs/` for anything longer).
