# Plan: AGENTS.md's own part agrees with the shared rules

The objective is
[`Objectives/1-prompt-audit-fixes/Objective.md`](../Objectives/1-prompt-audit-fixes/Objective.md).
The issue is #41.

```
 AGENTS.md
 ├─ shared rules block ......... not changed here
 └─ own part
    ├─ first paragraph ......... the reference to a workspace-level file goes
    ├─ Who writes the code ..... becomes the list of instructions that stand
    ├─ How changes land ........ the sentences on the plugin and on GOALS.md
    └─ Layout .................. rows for Objectives/, plans/ and plans.csv
 Objectives/1-prompt-audit-fixes/Objective.md .... new
 plans/objective-1-prompt-audit-fixes.md ......... new, this file
 plans.csv ....................................... new
```

## Context

AGENTS.md has two parts. The first part is the block of shared rules, between
its two markers. The second part is cpp_repl's own. The own part did not
agree with the shared rules in four places:

1. **Who writes the code.** The shared rules say when an agent writes code.
   The own part gave a different rule ("the user writes the code, agents
   assist"), and it kept grants that it called complete.
2. **A file that a clone does not have.** The first paragraph cited a
   workspace-level `AGENTS.md`.
3. **Folders that did not exist.** The shared rules name `Objectives/`,
   `plans/` and `plans.csv`.
4. **Two sentences out of date.** One said that an installed plugin follows
   the commits; an installed copy stays at its commit until it is updated.
   The other named a tool that no longer reads `GOALS.md`.

The block of shared rules is not changed here. A sync of the shared rules
brings its new text in a pull request of its own.

## Changes to AGENTS.md

**The first paragraph of the own part** becomes:

```
Guidance for AI agents working in this repository. The shared rules above
apply; the sections below add what is specific to cpp_repl.
```

**The section "Who writes the code"** keeps its heading, because
`skills/contribute-profile/SKILL.md` cites it, and keeps the two bullets
that say what the skills write. The grants that were complete (v0.1, the MCP
server) leave; git keeps them. The shared rule is not repeated, so the two
texts cannot drift apart. The section becomes:

```
## Who writes the code

The shared rules above say when an agent writes code. In this repository,
these instructions stand:

- **The plugin's skills, for whoever runs them.** The text of a skill is the
  specification of the files that the skill names.
  - An agent running `add-library` or `add-printer` writes the profile,
    prelude, printers, example and check report those skills describe.
  - An agent running `contribute-profile` in this repository writes a
    built-in profile: its module and header under
    `src/cpp_repl/profiles/<name>/`, its test, golden session, example and
    README row, and its line in `PRELUDE_NAMES` and in `docker.py`'s
    environment list.
- **A fix for a bug that the review of an agent's own pull request finds.**
  The agent writes the fix on the branch of that pull request. The review
  states the bug, and the fix brings the code to what its specification
  says. A change that goes further is new code.

No other instruction stands. For all other code, an agent follows the shared
rules above.
```

**In "How changes land",** the end of the release item and the GOALS.md item
become:

```
  patch number. The plugin has no version of its own: `plugin.json` names
  none, and an installed copy stays at its commit of main until
  `claude plugin marketplace update cpp-repl` and
  `claude plugin update cpp-repl@cpp-repl` run.
- **GOALS.md** is the roadmap summary; the board holds the work.
```

**The Layout table** gets two rows at its end:

```
| `Objectives/` | one folder per objective, `<N>-<short-name>/`: its `Objective.md`, written by a human, and the resources of that objective |
| `plans/`, `plans.csv` | one plan per file, `objective-<N>-<short-name>.md`; `plans.csv` lists every plan in one row, with the commit that implemented it |
```

## New files

- `Objectives/1-prompt-audit-fixes/Objective.md`: the objective, written by
  the human, with the six parts of the template.
- `plans/objective-1-prompt-audit-fixes.md`: this plan.
- `plans.csv`: the header `name,location,summary,date,implemented,commit`
  and the row of this plan. `implemented` is `no` and `commit` is empty
  until the change is on `main`. Merges here are rebases, and a rebase gives
  a commit a new name, so a later pull request writes `yes` and the commit.

## Checks

| Check | Expected |
| --- | --- |
| `diff <(git show origin/main:AGENTS.md \| sed '/architect:rules end/q') <(sed '/architect:rules end/q' AGENTS.md)` | no output: the block is untouched |
| `grep -n -i -E 'workspace-level\|workspace rule\|status tool\|grant' AGENTS.md` | no line |
| `grep -c '^## Who writes the code$' AGENTS.md` | `1` |
| `head -1 plans.csv` | `name,location,summary,date,implemented,commit` |
| `test -f Objectives/1-prompt-audit-fixes/Objective.md` | exit status 0 |
| `make check` | passes |
| CI on the pull request | passes |
