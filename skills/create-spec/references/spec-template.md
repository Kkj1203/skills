# Spec Template

Copy everything below the line into `specs/<slug>-spec.md`. Delete the `<!-- -->` guidance in the final draft. Sections marked (M) are mandatory. Include other sections only when they carry information for this change. Write all prose in ASD-STE100.

---

```markdown
---
id: <slug>
title: <Human-readable title>
status: draft
owner: <author>
reviewers: [<name>, <name>]
jira: <KEY-123 or none>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
supersedes: <spec id or none>
---

# <Title>

## Summary (M)
<!-- 2 to 4 sentences. Who is affected, what changes for them, and why now. A reviewer who reads only this section must know what they approve. -->

## Context (M)
<!-- The problem and the evidence: ticket, customer report, metric, or incident. Then the current state, with code references. Decisions do not go here. They go in Approach. If a reviewer from another team may not know a project term, define it in parentheses at its first use. -->

## Requirements
<!-- Use when the change has several behaviors or has NFRs. Without this section, the ACs are the requirements.
     FRs: one per capability, 1 or 2 sentences, new or changed behavior only. Reference Interfaces and UI text for detail. One regression FR for what must not change.
     NFRs: measurable qualities with a number. No lint or style rules. -->
### Functional
- **FR-1** The system MUST ... as Interfaces specifies.
- **FR-n** <Regression> ... MUST work as today.
### Non-Functional
- **NFR-1** ... p95 < <n> ms at <n> rps ...

## Design (M)
### Approach (M)
<!-- One overview sentence. Then the two tables. Add a decision only for a choice where a reviewer could ask "why". Source is the owner (with date) or "Design". If more than 2 components interact, add a Mermaid diagram. Prop lists, file changes, UI text, and current state do not go here. -->
<One overview sentence.>

| Component | Owns | Does not own |
|---|---|---|

| # | Decision | Reason | Source |
|---|---|---|---|
| D1 | | | |
### Interfaces
<!-- Full contracts: endpoints with request and response examples, function signatures, event payloads, config keys. -->
### UI text
<!-- Every string the user sees: labels, messages, notes, empty states. FRs and ACs reference this table. -->
| Where | Text |
|---|---|
### Data Changes
<!-- Schema changes as DDL or model diffs. Migration and backfill. Behavior while old code and new code run at the same time. -->
### Alternatives Considered
<!-- Include when a reviewer will probably suggest another approach. Give the tradeoff. -->

## Acceptance Criteria (M)
<!-- One AC per scenario: one setup, one flow, as many Then checks as the flow needs. Concrete values. Name the FRs or NFRs if Requirements exists. Cover every FR, every NFR, and every behavior in Interfaces. Include at least one failure or edge case for each major behavior.
     Variants of one scenario: one AC with a table. Refer to a row as AC-n.m.
     "Existing tests pass" goes in Done when. Lint rules go in Constraints. Library defaults need no AC.
     If one sentence has more than 25 words, use the vertical form. -->
- **AC-1** (FR-1) Given ..., when ..., then ...
- **AC-2** (FR-1)
  - Given: ...
  - When: ...
  - Then: ...
- **AC-3** (FR-2) For each case, ...

  | # | Given | Then |
  |---|---|---|
  | 1 | | |

## Test Plan (M)
<!-- Which ACs unit, integration, and e2e tests cover, and where these tests are. Test data. Any manual verification and the reason for it. -->

## Rollout and Rollback
<!-- Feature flag and default. Deploy order. Migration sequence. Rollback steps, and what happens to data that the new version wrote. Write steps as commands. -->

## Observability
<!-- Logs, metrics, and alerts that show the change works in production. Give their names. -->

## Risks
<!-- Risk, impact, mitigation. Do not list general risks that apply to every change. -->

## Open Questions (M)
<!-- Every [OPEN] and [ASSUMPTION] in the spec. Resolve or defer each one, with an owner, before status: approved. If there are none, write "None." -->
- **OQ-1** <question> Suggested owner: <name>. Blocks: <ID, slice, or "nothing">.

## Implementation Plan (M)
<!-- Ordered slices. One slice is one PR or one agent task. State what changes, where, and how to verify it. Do not state how to write the code. -->

### Slice 1: <name>
- **Delivers:** <FR, NFR, or AC IDs, or "Prerequisite for <IDs>">
- **Verified by:** <AC IDs> in <test file or suite>
- **Depends on:** none
- **Changes:**
  - `<component or file>` (new | modified | removed): <what changes, one line>
- **Interface impact:** <"See Interfaces" or "none">
- **Done when:** <observable conditions>
- **Constraints:** <limits that the spec does not make obvious, as commands, or "none">

## Changelog
<!-- Add after the first change to the spec once the PR is open. -->
- <YYYY-MM-DD> <change>
```
