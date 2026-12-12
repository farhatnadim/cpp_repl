# Objective 2: cpp-repl is ready for other people

## Objective

Other people can install cpp-repl from its release and use it, and the
first page on GitHub tells them in a few words why it exists.

## Context

The owner asked on 2026-12-12 for a review of the code, the presentation
and the documentation, so that cpp-repl is ready to be packaged and to be
installed by other people. The first page on GitHub must say concisely
what cpp-repl does: it addresses the present shortcomings of clang-repl.
It must show a simple use in a few lines, and it must say what still needs
to be done.

Resources:

- The review of 2026-12-12 and its check: the plan of this objective has
  the verdict, and the issues have the findings.
- `README.md` (655 lines on that day), `compare/README.md` and
  `tests/compat/results/`: the recorded runs of clang-repl alone and of
  cpp-repl.
- `GOALS.md` and the open issues: the work that is not done.
- Release v0.2.0: its wheel has no `--mcp`, which the README on main
  describes.

## Approach

The README becomes a front page of about 140 lines. Its reference text
moves to pages in `docs/`. The page opens with a table that shows the same
inputs in clang-repl alone and in cpp-repl, from recorded runs. Release
0.3.0 is a GitHub release; PyPI is a later step.

## Skills

None.

## Expected outcome

A visitor learns in one screen what clang-repl gets wrong and what cpp-repl
does about it, sees a session of a few lines, installs cpp-repl with the
commands on the page, and finds what is not done.

## Done when

- The README has about 140 lines: the problem, the table, a session, the
  install commands, the limits and the open work.
- Each section that left the README is in a page of `docs/`, or the plan
  names the page that has its content. No link is broken.
- The confirmed findings of the review on the documents, the package and
  its metadata are corrected. Each confirmed code defect that stays open
  has an issue, and one issue has the findings that no verifier checked.
- A wrong path in a file command keeps the session, and cpp-repl starts
  with libstdc++ 12.
- CI passes on each pull request, and each pull request is merged.
- Release 0.3.0 is on GitHub, the install commands of the README pass in
  a new Ubuntu 24.04 container, and `scripts/smoke.sh` passes with the
  wheel of the release.
