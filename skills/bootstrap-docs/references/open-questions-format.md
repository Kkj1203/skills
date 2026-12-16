# docs/OPEN_QUESTIONS.md format

This file is a **work queue, not permanent documentation.** It should shrink over time: when a question is answered, the answer moves into the right doc and the entry is deleted. The `grill` skill uses it as its agenda.

## File template

```markdown
# Open questions

Things agents and the bootstrap process could not verify from the code.
Answer them with the module owners using the `grill` skill, or edit directly:
put the answer in the right doc, then delete the entry.

Agents: before changing an area with an open 🔴 question, ask a human.
If you find something you can't verify, add an entry with the next free number.

**Status:** N 🔴 · N 🟡 · N 🟢 — last updated YYYY-MM-DD

## 🔴 High — safety or correctness

### Q-001 · <area> · <type>
**Question:** <one specific, answerable question>
**What we found:** <evidence with file:line — enough that the answerer needn't search>
**Our best guess (🔍):** <your hypothesis, so most answers become yes/no>
**Why it matters:** <what goes wrong if the guess is wrong>
**Who likely knows:** <role/module owner; name from git history if available>
**Status:** Open

## 🟡 Medium — quality

## 🟢 Low — nice to know
```

## Field rules

- **Area**: folder or module (`resolution/`, `api/`, `repo-wide`). Lets questions be routed per owner.
- **Type**: one of Commands, Repo map, Conventions, Landmine, Restricted, Architecture, Glossary, Business rule.
- **Question**: one question per entry; answerable in a sentence. Bad: "How does resolution work?" Good: "Is `fallback_resolver` used in production, or only in eval?"
- **Best guess**: always give one. A question without a guess costs the expert far more time.
- **Status**: `Open`, `Partially answered — <what's known>`, or `Reassign — <who to ask instead>`.

## Priority

- 🔴 **High** — getting it wrong could corrupt data, leak secrets, hit a live system, break production behaviour, or make an agent delete/rewrite something important. Also: which pattern to follow when competing conventions exist in heavily edited code.
- 🟡 **Medium** — getting it wrong produces poor-quality or inconsistent code, or wastes significant time.
- 🟢 **Low** — background understanding, history, naming.

Keep 🔴 honest. If everything is 🔴, nothing is. Typical first run: a handful of 🔴, more 🟡, the rest 🟢.

## Numbering

Never reuse numbers. Answered/deleted IDs stay retired so references in old MRs stay unambiguous.
