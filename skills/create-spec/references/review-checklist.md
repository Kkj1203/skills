# Spec Self-Review Checklist

A reviewer subagent with no other context runs these checks (see step 6 in SKILL.md). Report each failure with its location and a proposed fix.

## Structure
- [ ] All mandatory sections are present: Summary, Context, Design (with Approach), Acceptance Criteria, Test Plan, Open Questions, Implementation Plan.
- [ ] Each optional section carries information for this change. Remove empty or generic ones.
- [ ] Detail depth is even across the sections you included.
- [ ] No fact appears in two sections. Search for repeated feature lists, formats, error codes, and UI strings.
- [ ] Context has no decisions. Approach has an overview sentence, a responsibilities table, and a decisions table, with no prop lists, file changes, UI text, or current state.

## Requirements and ACs
- [ ] No FR has more than 2 sentences or repeats a detail from Design or Interfaces.
- [ ] No two FRs ship in the same slice and share ACs.
- [ ] Only the regression FR describes unchanged behavior. No FR describes a library default.
- [ ] Every NFR is a measurable quality with a number or `[OPEN]`. No NFR is a lint or style rule.
- [ ] Each AC is one scenario. Variants of one scenario are rows of one table.
- [ ] No AC says that existing tests pass or checks a lint rule.

## Traceability
- [ ] With Requirements: every FR and NFR has at least one AC. Every AC names an existing FR or NFR.
- [ ] Every behavior in Interfaces has an AC or a table row: each status code, each flag state, and the effect of each config key.
- [ ] Every AC is in the "Verified by" line of a slice. Every FR and NFR is in the "Delivers" line of a slice.
- [ ] No claim contradicts another claim. For example, a risk is not both agreed and `[OPEN]`.
- [ ] Every metric or log that Rollout or Observability refers to is defined.

## Testability
- [ ] ACs use concrete values. Search for "correctly", "properly", "as expected", "appropriate", "works".
- [ ] Each major behavior has at least one failure or edge-case AC.

## Grounding
- [ ] Every code reference resolves. Verify with grep.
- [ ] New components are labeled as new.
- [ ] Interfaces are complete enough to write a client or a test without the implementation.
- [ ] Every inline `[OPEN]` and `[ASSUMPTION]` is in Open Questions with a suggested owner.

## Implementation Plan
- [ ] Every slice has all fields: Delivers, Verified by, Depends on, Changes, Interface impact, Done when, Constraints.
- [ ] A preparatory slice says "Prerequisite for <IDs>" and names its own tests.
- [ ] No slice contains code, line numbers, step-by-step edits, or internal helper names.
- [ ] No slice changes more than about 3 components.
- [ ] Done when lists observable conditions.
- [ ] Each slice merges without breaking main. Dependencies form a valid order.

## ASD-STE100
- [ ] Procedural sentences have 20 words max. Descriptive sentences have 25 words max.
- [ ] Paragraphs have one topic and 6 sentences max.
- [ ] Active voice. No progressive or perfect tenses. No `-ing` verb forms except in technical names.
- [ ] No semicolons, contractions, or words from the substitution table in `ste100.md`.
- [ ] One term per concept across the whole spec. No noun cluster has more than 3 nouns.
- [ ] Instructions are commands, with the condition first.
- [ ] Clarifying questions and the PR body also follow STE.
