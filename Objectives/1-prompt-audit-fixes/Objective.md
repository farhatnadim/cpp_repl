# Objective 1: the fixes of the prompt audit

## Objective

AGENTS.md gives agents one consistent set of instructions, and every
path that it names exists.

## Context

A prompt audit on 2026-12-11 read the instruction files that an agent
session loads in this repository. It found three rules on who writes
the code, rules that name folders this repository did not have, a
reference to a file that does not exist, and two sentences that were
out of date.

## Approach

The shared rules say when an agent writes code. The section "Who writes
the code" lists the instructions that stand. Each objective has one
folder.

## Skills

None.

## Expected outcome

An agent that reads AGENTS.md finds one rule on who writes the code,
and finds `Objectives/`, `plans/` and `plans.csv` where the shared
rules say they are.

## Done when

- The section "Who writes the code" agrees with the shared rules.
- `Objectives/`, `plans/` and `plans.csv` exist, and `plans.csv` lists
  the plan of this objective.
- AGENTS.md names no file that does not exist.
- `make check` passes and the pull request is merged.
