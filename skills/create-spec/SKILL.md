---
name: create-spec
description: Create or revise engineering specs and raise them as PRs in Unilog's AI-native SDLC, where a merged spec is the contract that implementation (human or coding agent) builds against. All output follows ASD-STE100 Simplified Technical English. Use whenever someone wants to spec out, design, or scope a feature, bug fix, refactor, migration, or integration before writing code; turn a Jira ticket, PRD, Outline doc, Slack thread, or rough idea into a spec; asks for a design doc, tech spec, RFC, or "a plan before we build". Trigger even when the word "spec" is absent, e.g. "let's think through how we'd add X before coding it". Do not use for implementing an approved spec, except to amend that spec, or for work on review comments after the PR is open.
---

# Create Spec

A spec is the reviewed contract between whoever asked for a change and whoever implements it, often a coding agent. Lifecycle:

```
draft -> self-review -> PR raised (this skill ends here) -> human review -> merged -> implementation
```

The implementing agent reads the spec cold, with no access to the conversation that produced it. So every requirement must be checkable, every decision must carry its reason, and every unresolved item must be visibly marked.

## Language: ASD-STE100

Write everything you produce in this workflow in ASD-STE100: the spec, clarifying questions, summaries to the user, the commit message, and the PR body. Exclude code, identifiers, file paths, command output, API payloads, and quoted text. Table cells and headings can be noun phrases.

Reviewers across teams approve the spec, and an agent implements it literally. Short sentences, one meaning per word, and active voice remove ambiguity for both.

Read `references/ste100.md` before you write the first clarifying question. RFC 2119 keywords (MUST, SHOULD, MAY) stay in requirements as defined terms, in capitals.

## Conventions

Check `specs/README.md` and `CLAUDE.md` for repo overrides. Defaults:

| Item | Default |
|---|---|
| Location | `specs/<slug>-spec.md` (flat, one file per spec) |
| ID | the slug; Jira key goes in frontmatter when one exists |
| Branch | `spec/<slug>` |
| PR label | `spec` |
| Status values | `draft`, `in-review`, `approved`, `implemented`, `superseded` |

## Workflow

**How to ask.** Ask every question that has choices with the `AskUserQuestion` tool, so the user answers in the terminal UI:

- Put independent questions in one call, so the widget shows them together. The tool takes up to 4 questions in one call. If you have more, send the next call after the user answers.
- Ask a dependent question (one whose wording or options depend on an earlier answer) only after that answer.
- Keep `header` at 12 characters or less, for example "Bad rows".
- Give 2 to 4 options. Put the default first, with "(Recommended)" at the end of its label. Put the reason in the option `description`.
- Do not add an "Other" option. The tool lets the user type a free answer.
- Wait for the answers before you continue.

Use a plain text message only for an open question with no useful choices, such as the first intake question. If the tool is not available, ask in plain text, one question per message, in the format in step 3.

### 1. Intake

If the user did not ask for a spec explicitly, confirm before you start. Ask with the widget: options "Spec and PR" and "Sketch in chat". Continue with this workflow only if they want the spec.

Gather the ask. If the user references a Jira ticket, Outline doc, or other source and a connector or CLI can read it, read it yourself. State in one or two sentences who is affected, what changes for them, and why now.

If the user gave no ask (for example, `/create-spec` with no arguments), ask only: "What change do you want to spec? Give one or two sentences, or a Jira key or doc link." Get the rest (why now, ID scheme, spec location) from the repo or from the questions in step 3.

### 2. Ground in the codebase

Explore before asking. Read the code paths the change touches, their tests, existing specs, and recent commits in the area. Record the current state with file paths and symbol names, so reviewers can verify claims and the implementer knows where to start.

Don't ask what the repo can answer (which ORM, where routes live, how errors are returned). Ask what only a human knows: business rules, priorities, acceptable tradeoffs.

### 3. Clarify

Ask every question that needs a human decision. A gap you don't ask about becomes a silent assumption the implementing agent builds on.

First make the full list of questions for yourself. Ask only questions where a different answer changes a requirement, an AC, or the design. Order them: questions that change the design first, then the others.

Then ask them in rounds:

1. **Round 1.** Ask every question that does not depend on another answer. Put the design questions first. Use as few calls as possible, with up to 4 questions in each call.
2. **Update.** After the answers, update your list. An answer can remove a question or add one.
3. **Next round.** Ask the questions that depended on those answers, and any new ones.
4. Repeat until no questions remain.

Before the first call, tell the user in one line how many questions you have. If more calls follow the current one, add "Use defaults for the rest" as the last option of the last question in the call, if there is room.

Example `AskUserQuestion` call with two independent questions:

```json
{
  "questions": [
    {
      "question": "If one row in the import file has an error, what must the system do?",
      "header": "Bad rows",
      "multiSelect": false,
      "options": [
        { "label": "Import valid rows (Recommended)", "description": "Return an error report for each bad row. OrderUploadService.java does this now, so users expect it." },
        { "label": "Reject the file", "description": "Import nothing if one row has an error." }
      ]
    },
    {
      "question": "What is the maximum number of rows in one import file?",
      "header": "Row limit",
      "multiSelect": false,
      "options": [
        { "label": "5,000 (Recommended)", "description": "The largest file in the last 90 days has 3,200 rows." },
        { "label": "10,000", "description": "More headroom. Needs the batch insert in Slice 2." },
        { "label": "Use defaults for the rest", "description": "Apply the recommended answer to this and every question that is not asked yet." }
      ]
    }
  ]
}
```

Text format, only if the tool is not available (one question per message):

> Question 3 of 7. If one row in the import file has an error, what must the system do?
> Default: Import the valid rows. Return an error report for each bad row.
> Reason: The order upload in `OrderUploadService.java` does this now. Users expect the same behavior.

If the user picks "Use defaults for the rest", use the defaults for the questions not asked yet and mark each one `[ASSUMPTION]` in the spec, because the user did not see them. If the user skips a question, mark it `[OPEN]`.

### 4. Draft

Follow `references/spec-template.md`. Use `references/example-spec.md` to calibrate detail and STE style.

**Sections.** Summary, Context, Design, Acceptance Criteria, Test Plan, Open Questions, and Implementation Plan are mandatory. Add an optional section (Requirements, Interfaces, UI text, Data Changes, Alternatives Considered, Rollout and Rollback, Observability, Risks, Changelog) only when it carries information for this change. Omit it otherwise. Tell the user in one line which optional sections you included and why. Keep detail depth even across the sections you include.

**Writing rules:**

- **Single source.** Each fact lives in one section. Other sections reference it.

  | Section | Holds |
  |---|---|
  | Context | The problem and the current state |
  | Requirements | Behavior |
  | Approach | Structure and decisions |
  | Interfaces | Contracts, formats, config keys, events |
  | UI text | Every string the user sees |
  | Slices | File changes and constraints |

- **Stable IDs.** `FR-1`, `NFR-1`, `AC-1`. Never renumber after the PR opens. Strike through removed items (`~~FR-4~~ Removed: <reason>`) so review comments stay valid.
- **FRs: one per capability, short.** 1 or 2 sentences each. If two FRs ship in the same slice and share ACs, merge them. An FR usually maps to one slice. Write FRs only for new or changed behavior, and put everything that must not change in one regression FR. Do not write an FR for a library or framework default unless the spec changes it.
- **NFRs: measurable qualities only.** Performance, scale, availability, security, with a number: "p95 < 300 ms at 50 rps". If nobody knows the number, mark it `[OPEN]`. Repo rules that lint or a contract already enforce go in slice Constraints.
- **ACs: one per scenario.** One setup and one flow, with as many Then checks as the flow needs. Write variants of one scenario (status codes, validation errors, input cases) as rows of one table, and refer to a row as AC-n.m. Give only the setup the check needs, with real values. "Given a list with 3 items, when the user exports it, then the CSV has 4 rows" is testable. "Export works correctly" is not.
- **Not an AC.** "Existing tests pass" goes in Done when. Lint and style rules go in Constraints. Library defaults need no AC. Persistence across reloads is one AC for all preferences.
- **Traceability.** With a Requirements section, every FR and NFR has at least one AC, and every AC names its FRs or NFRs. Without one, the ACs are the requirements. Every behavior in Interfaces (each status code, flag state, and config effect) has an AC or a table row. Every AC is in the "Verified by" line of a slice.
- **Approach shape.** One overview sentence, a responsibilities table (Component, Owns, Does not own), and a decisions table (Decision, Reason, Source). Add a decision only for a choice where a reviewer could ask "why". If more than 2 components interact, add a Mermaid diagram. Prop lists, file changes, UI text, and current state do not go here.
- **Real code references.** `path/to/file.py:ClassName.method`. Label new components as new.
- **Full interfaces, no implementation logic.** API shapes, schema changes, event payloads, and public signatures go in full. Algorithm internals stay with the implementer.
- **Visible uncertainty.** Mark `[ASSUMPTION]` and `[OPEN]` inline, and collect them in Open Questions with a suggested owner.

### 5. Implementation Plan granularity

Each slice says **what changes, where, and how to verify it**. It leaves **how to write the code** to the implementer. One slice is one PR or one agent task.

**Too high-level** (implementer re-derives scope, reviewer can't check coverage):
> Slice 2: Build the export endpoint.

**Too detailed** (duplicates code review, goes stale on the first refactor):
> Slice 2: In `SavedListController.java` after line 84, add a `@GetMapping` method `exportCsv`. Create a `StringWriter`, loop over `items` ...

**Right level:**
> ### Slice 2: Export endpoint
> - **Delivers:** FR-1, FR-2, NFR-1
> - **Verified by:** AC-1 to AC-3 in `SavedListExportIT.java`, AC-5 in the Gatling suite
> - **Depends on:** Slice 1
> - **Changes:**
>   - `SavedListController` (modified): add the export endpoint. See Interfaces.
>   - CSV writer for saved lists (new): write rows in the format in Interfaces.
>   - `FeatureFlags` and export config (modified): add `lists.csvExport` (default off) and `lists.export.maxItems` (default 1000).
> - **Interface impact:** New endpoint and config key. See Interfaces.
> - **Done when:** AC-1 to AC-3 and AC-5 pass.
> - **Constraints:** Do not change the existing `getList` endpoint.

A preparatory slice with no user-visible behavior writes "Prerequisite for <IDs>" in Delivers and names its own tests in Verified by.

Leave out code, line numbers, step-by-step edits, internal helper names, and commit order. Split a slice that changes more than about 3 components. Every slice must merge without breaking main.

### 6. Self-review (local, cold reader)

Self-review happens locally, before the PR. A reviewer that shares your context fills gaps from memory and misses them. So get the review from a subagent that has no context from this conversation.

1. Save the draft to `specs/<slug>-spec.md`.
2. Start a subagent. Give it only the paths below and this prompt. Do not give it the conversation, the clarifying answers, or your notes.

```
Review the spec at specs/<slug>-spec.md as a cold reader. You have no other context.
1. Check it against <skill-dir>/references/review-checklist.md. Use <skill-dir>/references/ste100.md for the STE checks. Verify each code reference in the repo.
2. Act as the implementer of each slice in turn. List each item you would have to guess.
3. Return each failed check with its location and a proposed fix. Then return the list of guesses.
Do not edit the spec.
```

3. Fix each finding. A guess means the spec is missing information: add it, or add an `[OPEN]` item.
4. If the fixes change requirements, ACs, or slices, run the review again with a new subagent.
5. If items need a human decision, ask them as in step 3.

If subagents are not available, run the checklist yourself and tell the user that the review was not independent.

### 7. Ask, then raise the PR

Do not commit, push, or open the PR until the user says yes. First show:

- The spec path and a one-line summary.
- The optional sections you included and why.
- The FR, NFR, and AC counts, and the open questions.
- The proposed reviewers.

Then ask with the widget: "Raise the PR?", with options "Raise the PR" and "Change the spec first". Stop and wait for the answer. If the user asks for changes, apply them. If the changes affect requirements, ACs, or slices, run the self-review in step 6 again. Then ask again.

When the user says yes, set `status: in-review` in the frontmatter. Then:

```bash
git checkout -b spec/<slug>
git add specs/<slug>-spec.md
git commit -m "spec(<slug>): add spec for <title>"
git push -u origin spec/<slug>
```

Open the PR with `gh pr create` or `glab mr create`, depending on the remote. Body, in STE:

```markdown
## Spec: <title>

**Jira:** <key or N/A>

<Summary section, verbatim>

### Reviewer focus
- <2 to 4 decisions that need the most attention, each with its section or ID>

### Open questions (resolve before merge)
- [ ] OQ-1: <question> (owner: <name>)

### Not in this PR
This PR has no code. Implementation starts after merge, one slice at a time.
```

Give the user the PR link. The skill ends here. Human review, approval, and status changes after the PR opens are outside this skill.
