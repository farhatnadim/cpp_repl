# AGENTS.md

<!-- architect:rules start — shared rules, edited in The_Architect/rules/AGENTS.rules.md -->

## Contribution rules

1. **This file is not an agentic dump.** Its rules are entered only by a
   human: in writing, or by dictation assisted by an agent.
2. **Follow a proper software development life cycle.** Every feature and
   every bug has proper requirements, a proper specification and a proper
   implementation, and everything lands by merge request. A merge request
   may be reviewed by an agent, depending on its severity and the size of
   the change, but not necessarily.
3. **Requirements and specifications may be written by the planning agent
   or by a human.**
4. **Humans or agents write the code, after proper adherence to the
   software development life cycle.** Keep the build and the tests honest;
   write the docs.
5. **Requirements and specification are different things, and everyone,
   human or agent, keeps them apart.** A requirement says what the system
   must do, in general terms, and names no technology. A specification is
   the specific instance of the requirements that led to the current
   program; it names the technology. A technology is named in a
   requirement only when the system is defined by it: if the system must
   run on Linux, Linux is in the requirements; if it happens to be written
   in Python, Python is in the specification.
6. The input of every plan is a human written objective 
   **Name every plan after its objective, and list every plan in
   `plans.csv`.** A plan file is in the `plans/` directory and is named
    `objective-<N>-<short-name>.md`. `<N>` is the number of the objective
   in the Objectives/ folder. No other plan name is allowed.
   `plans.csv` is in the project root and has one row for each plan, with
   these columns: `name`, `location`, `summary`, `date`, `implemented`,
   `commit`. `implemented` is `yes` or `no`. `commit` holds the commit
   that implemented the plan, and is empty while `implemented` is `no`.
   The agent that writes a plan adds its row in the same merge request.
   The agent that implements the plan updates its row.
7. Every Objective.md should follow the following general template 
   Objective section, that states the objective of the task, regardless of how small it is
   a Context  section provides context and contains resources for the agent to use that are predefined
   an approach section a human preferred approach to solve the problem, it can be left empty
   skills : specific agentic skills to use 
   expected outcome : Human defined outcome
   Done when : tell the agents what are the needed output to achieve the goal
8. **Start from the GitHub issues.** All work starts from an
   issue in the GitHub repository of the project. If no issue
   exists for the work, the agent writes one first. When a new
   session starts in a repository, the agent lists the open
   issues of that repository and reminds the human of them.
9. **Agents never write code unless the specification describes that
   code in written English, and only after the explicit instruction of
   the human.**
10. **Delete each branch after its merge, and keep each open branch
    current.** When the pull request of a branch is merged into the main
    branch, the agent deletes that branch, on GitHub and on the local
    computer. No merged branch stays. While a branch is not merged into
    the main branch, the agent keeps it up to date with the main branch,
    so that it does not become stale.

## Communication

**If something can be explained with a picture, a graph, a workflow or an
animated GIF, do it before writing.**

**Write in ASD-STE100, Simplified Technical English, the aerospace
standard.** At least 80% of the text follows it; connective words may be
added if needed.

<!-- architect:rules end -->

Guidance for AI agents working in this repository. The shared rules above
apply; the sections below add what is specific to cpp_repl.

## What this project is

`cpp-repl` is a C++ REPL: a Python front end over LLVM's `clang-repl`. It
reads whole blocks, rewrites the shapes clang-repl gets wrong, prints values,
keeps a journal so that a crash or Ctrl-C costs a replay, and converts between
`.cpp` files and sessions. Profiles (`eigen`, `glm`, `torch`, `usd`) and
project configuration (`cpp-repl.toml`, `compile_commands.json`) point it at
a library. It runs clang-repl 23 and newer; Docker images carry the release
and LLVM's snapshot. It installs from the wheel of a GitHub release
(`pipx install URL` or `uv tool install URL`); PyPI waits.

The repository is also a Claude Code plugin (`.claude-plugin/`). Its skills,
in `skills/`, run C++ for an agent (`run-cpp`) and add a library to cpp-repl
(`add-library`, `add-printer`, `contribute-profile`). It declares an MCP
server too, `cpp-repl --mcp`, so that Claude Code and any MCP client call
cpp-repl as a tool.

It began as a fork of `openusd-tutorial/repl/usd-repl` on 2026-10-13. Since
2026-10-16 the tutorial's `repl/usd-repl` is a launcher over cpp-repl's usd
profile, which its CMake build fetches at a pinned commit: fixes land here,
and the tutorial moves its pin.

## Who writes the code

The shared rules above say when an agent writes code. In this repository,
these instructions stand:

- **The plugin's skills, for whoever runs them.** The text of a skill is the
  specification of the files that the skill names.
  - An agent running `add-library` or `add-printer` writes the profile,
    prelude, printers, example and check report those skills describe.
  - An agent running `contribute-profile` in this repository writes a
    built-in profile: its module and header under
    `src/cpp_repl/profiles/<name>/`, its test, golden session, example,
    its README row and its rows in `docs/configuration.md` and
    `docs/limits.md`, and its line in `PRELUDE_NAMES` and in `docker.py`'s
    environment list.
- **A fix for a bug that the review of an agent's own pull request finds.**
  The agent writes the fix on the branch of that pull request. The review
  states the bug, and the fix brings the code to what its specification
  says. A change that goes further is new code.

No other instruction stands. For all other code, an agent follows the shared
rules above.

## Layout

| Path | What it holds |
| --- | --- |
| `src/cpp_repl/lexer.py` | C++ tokens, statement boundaries, when an input is complete, what to send |
| `src/cpp_repl/sources.py` | `.cpp` and `.repl` files as inputs |
| `src/cpp_repl/config.py` | flags, profiles, `cpp-repl.toml`, `compile_commands.json`, the clang-repl binary; `LLVM_RELEASE` and `MIN_VERSION` |
| `src/cpp_repl/pch.py` | the preludes as a precompiled header, built once per configuration |
| `src/cpp_repl/preload.py` | the session's libraries loaded into clang-repl as it starts, core dumps off first |
| `src/cpp_repl/backend.py` | one clang-repl process and the end-of-output marker protocol |
| `src/cpp_repl/session.py` | the journal, recovery, redefinition, commands, `%save-cpp` |
| `src/cpp_repl/server.py` | `--serve` and `--connect`: one session on a Unix socket |
| `src/cpp_repl/mcp.py` | `--mcp`: the session served to an MCP client on stdin and stdout, the plugin's server |
| `src/cpp_repl/diagnostics.py` | what is shown of clang's diagnostics: brief or full |
| `src/cpp_repl/docker.py` | `--docker`: the mounts, the environment, the image's build |
| `src/cpp_repl/ui.py`, `painter.py` | prompt_toolkit or readline input; colour |
| `src/cpp_repl/prelude/` | `cpp_repl.h`, the C++ every session starts from |
| `src/cpp_repl/profiles/` | one Python module and one header per library |
| `src/cpp_repl/docker/` | the Dockerfile for the images (clang-repl from apt.llvm.org, the snapshot, a build from source) and its README; in the package, so that `cpp-repl --docker` builds the image from an install |
| `src/cpp_repl/__init__.py` | `__version__`, the one place the version lives |
| `bin/` | `cpp-repl` and `cpp-repl-docker`, run from the checkout |
| `examples/` | one `.repl` session per profile, with its command on the first line |
| `tests/` | unit tests, a fake clang-repl, golden sessions, compat probes and their results |
| `scripts/` | `compat_table.py` and `compat_diff.py` (the table of `docs/why-a-front-end.md`, a probe diff), `check_tutorial.py` (the transcripts of the tutorials and of the README against runs), `parity.py` (the OpenUSD tutorial's lessons against their compiled programs), `smoke.sh` (the first test of a release on a machine), `track_issue.sh` |
| `docs/usage.md`, `configuration.md`, `claude-code.md`, `why-a-front-end.md`, `limits.md`, `development.md` | the reference that the README links |
| `docs/tutorials/` | six walks through cpp-repl, every transcript checked against a run |
| `docs/platforms.md` | where cpp-repl runs (Linux; WSL2 and Docker Desktop elsewhere), and how a release is smoke-tested on each machine |
| `compare/` | one session typed into raw clang-repl and into cpp-repl, side by side |
| `bench/` | NumPy vs Eigen in the REPL vs native Eigen |
| `bench/agents/` | Claude Code with and without cpp-repl on Terminal-Bench's C++ tasks, through Harbor: the agent, the runner, the report |
| `.claude-plugin/` | the plugin and marketplace manifests; the plugin root is the repo root |
| `skills/` | the plugin's skills: a `SKILL.md` each, with `reference/`, `scripts/` and `templates/` where the skill has them |
| `evals/` | `claude plugin eval` cases for the skills, and `headless.py`, which runs them with `claude -p`; results go to `evals/results/` (ignored) |
| `.github/workflows/` | `check.yml` (the suite and the wheel on a pull request), `release.yml` (a tag's wheel and GitHub release), `track.yml` (clang-repl's snapshot and release, weekly) |
| `Objectives/` | one folder per objective, `<N>-<short-name>/`: its `Objective.md`, written by a human, and the resources of that objective |
| `plans/`, `plans.csv` | one plan per file, `objective-<N>-<short-name>.md`; `plans.csv` lists every plan in one row, with the commit that implemented it |

## Commands

```
make check          # before a pull request: every test against the host's clang-repl (23 or newer), the wheel, then claude plugin validate
make check-docker   # the same inside cpp-repl:llvm23, built first: what CI runs
make pr             # make check, push the branch N-slug and open its pull request, which closes issue N
make issue KIND=bug|feature|task TITLE="..." [BODY="..."]   # file an issue on the board
make test           # unit and fake-backend tests; no clang-repl needed
make test-host      # everything, against the host's clang-repl (with one older than 23 the backend tests skip)
make test-docker    # the suite inside cpp-repl:llvm23 (make test-snapshot: in the snapshot's image)
make wheel-check    # build the wheel with uv and run cpp-repl from it
uv run cpp-repl     # a clone through uv: its .venv from uv.lock, nothing installed
scripts/smoke.sh [WHEEL]   # the first test of a release on this machine: the wheel in a fresh venv, then a developer's first steps
make tutorials      # the transcripts of docs/tutorials and of the README against runs (make tutorials-update rewrites them)
make parity         # the OpenUSD lessons through cpp-repl -p usd against their compiled programs
make compat         # what raw clang-repl does with the inputs cpp-repl rewrites (make compat-docker: in the images)
make compat-table   # the table of docs/why-a-front-end.md, written between its markers from tests/compat/results
make compat-diff    # a probe run against the checked-in results (FILE=tests/compat/results/compat-llvm-snapshot.json)
make track          # what track.yml runs weekly: the snapshot image, the suite and the probes in it, the probes diffed
make docker         # build cpp-repl:llvm23 (make docker-snapshot: LLVM main; make docker-bench: the benchmark's)
make bench-quick    # a 3-minute benchmark run in the bench image
make agents-smoke   # bench/agents tier 0 through Harbor; make agents-bench TIER=1, make agents-report
make version VERSION=x.y.z   # on an issue branch: set the version and the README's wheel, commit; then make pr
make tag            # on main, after the merge: tag vX.Y.Z and push it
claude plugin validate .   # the plugin's manifests and skills
evals/headless.py --case <case>   # one skill eval with claude -p; real model calls
claude plugin eval . --case <case> --runs 1 --ablation none   # the same, where its sandbox runs
```

## How changes land

Since v0.1.0 (2026-10-16) work is tracked on GitHub and lands by pull request,
for the user and for agents alike.

- **An issue first.** A bug, a feature or a task is an issue on the board,
  project 18 (github.com/users/farhatnadim/projects/18), before it is code:
  `make issue KIND=bug|feature|task TITLE="..." [BODY="..."]`, which files it
  with the label and puts it on the board (`gh issue create --project` fails
  in gh 2.45), or the forms on the web, which do the same. A problem not fixed
  on the spot is filed the same way. A title is one sentence that states the
  fact.
- **A branch per issue.** `gh issue develop N --checkout` makes `N-slug`,
  linked to the issue. Nothing goes to main directly: a ruleset requires a
  pull request with a passing `check`, for the owner too.
- **`make check` before the pull request.** Every test against clang-repl 23
  or newer, the wheel, then `claude plugin validate`. CI
  (`.github/workflows/check.yml`) runs the suite again inside the
  `cpp-repl:llvm23` image, `make check-docker`, and the wheel on a runner
  with clang-repl 23 from apt.llvm.org. `make pr` runs `make check`, pushes,
  and opens the pull request titled as the issue, with `Closes #N`. A pull
  request that closes no issue fails CI.
- **CI on the pull request is the evidence;** a passing local run is not.
  Merges are rebases, the branch is deleted on merge, the issue closes with
  it. The user merges (`gh pr merge --rebase`, or `--auto` to queue it),
  unless they tell the agent to. An agent never closes an issue.
- **A release** is a tag `vX.Y.Z` on main. `make version VERSION=x.y.z` on
  an issue branch sets `src/cpp_repl/__init__.py` and the README's wheel,
  and `make pr` lands it; `make tag` on main then tags and pushes, and
  `.github/workflows/release.yml` builds the wheel, runs it against
  clang-repl 23 and makes the GitHub release with the sdist and the wheel.
  PyPI waits: the workflow's publish job runs once the repository variable
  `PYPI_PUBLISH` is `true` and pypi.org has the pending publisher, through
  trusted publishing. From the merge of the version's pull request to the
  end of the tag's workflow, the README names a wheel that does not exist
  yet: `make tag` follows the merge at once. A tag never moves: a botched
  release is the next patch number. The plugin has no version of its own:
  `plugin.json` names none, and an installed copy stays at its commit of
  main until `claude plugin marketplace update cpp-repl` and
  `claude plugin update cpp-repl@cpp-repl` run.
- **GOALS.md** is the roadmap summary; the board holds the work.

## Tracking clang-repl

`config.LLVM_RELEASE` is the release the Docker images carry and CI runs
(23); `MIN_VERSION` is the oldest cpp-repl accepts. The Makefile's `LLVM`,
the default image, the Dockerfile's `ARG LLVM_MAJOR` and the checked-in
`tests/compat/results/compat-llvm23.json` follow it, and
`tests/test_package.py` checks that they agree. `make compat-table` writes
the table of `docs/why-a-front-end.md` between its markers, and a test fails
when the table differs from the results.

`.github/workflows/track.yml` runs every Monday and on demand: the snapshot
image (LLVM main) and the release image are built, the suite and the compat
probes run in each, and the verdicts are diffed against the checked-in
results. A changed verdict, a failing test, or apt.llvm.org carrying the next
major files a task issue, or adds to the open one, with the diff and the run,
whose artifacts hold the new JSON and the test log. The snapshot never runs
on a pull request: it changes under the branch. The transcripts of the
tutorials and of the README are recordings of one clang-repl
(`<!-- clang-repl: 23 -->`), so
`make test-snapshot` skips them; the probes and the rest of the suite are
the snapshot's signal.

When the issue comes:
1. `gh issue develop N --checkout`; `gh run download RUN -n compat-snapshot
   -D tests/compat/results/`, or `make docker-snapshot compat-snapshot`;
   read the diff.
2. A failing test is a cpp-repl bug to fix. A verdict that moved from a
   workaround to `works` changes no code.
3. `make compat-table`, adjust the prose under the table, `make pr`.

When apt.llvm.org carries the next major, say 24:
1. `LLVM_RELEASE = 24` in `config.py`, `ARG LLVM_MAJOR=24` in the Dockerfile
   (both stages); `MIN_VERSION` stays until something needs the newer one.
2. `make docker test-docker`; fix what fails.
3. `make compat-docker compat-table`: `compat-llvm24.json` joins the table,
   the snapshot moves on, `compat-llvm23.json` stays.
4. clang-24 and clang-tools-24 on the host, `make tutorials-update`, read
   the diff, and the `<!-- clang-repl: 24 -->` pins of the tutorials and of
   the README.
5. The prose that names 23: README, `docs/`, this file, `src/cpp_repl/docker/README.md`,
   the skills, the workflows' comments.
6. `make pr`, then a release: `DEFAULT_IMAGE` ships in the wheel.

## Using cpp-repl from an agent

cpp-repl's prompt waits for a terminal, which an agent does not have. Run it
one of these ways:

```
cpp-repl <<'EOF'                          # inputs piped in: each echoed, then its output
std::vector<int> v{3, 1, 2};
std::ranges::sort(v);
v
EOF
cpp-repl --batch -q --timeout 60 prog.cpp # files: the program's output, exit status the program's
cpp-repl --serve repl.sock > serve.log 2>&1 &   # a session that stays: --connect runs in it
cpp-repl --mcp                            # an MCP server on stdin and stdout: the plugin's; any MCP client runs it
```

- **`--batch` runs files only.** With none it exits 2.
- **A `return` from `main()` ends the run,** and the files after it do not
  run. To read a program's variables after it, run it with `--connect` in a
  `--serve` session, then send the reads with `--connect`.
- **`--json`** gives one object per input. The exit status is the program's:
  2 means cpp-repl could not start.
- **Inside this checkout, run `bin/cpp-repl`.** With the plugin installed,
  `cpp-repl` on Claude Code's PATH is the installed copy. Load the working
  tree with `claude --plugin-dir .`, with the installed copy turned off in
  `.claude/settings.local.json`:
  `{"enabledPlugins": {"cpp-repl@cpp-repl": false}}`.

The skills are the full procedures, for any agent that can read Markdown:
`skills/run-cpp/SKILL.md` for running C++ and reading the result,
`skills/add-library/SKILL.md` for a library that cpp-repl cannot load yet,
`skills/add-printer/SKILL.md` for a type that prints badly, and
`skills/contribute-profile/SKILL.md` for a built-in profile in this
repository. `docs/tutorials/04-scripts-and-agents.md` shows each command
with its output.

## Probing clang-repl directly

- Point `HOME` and `TMPDIR` at a scratch directory, and start the process with
  `RLIMIT_CORE=0` or send `prctl(PR_SET_DUMPABLE, 0, 0, 0, 0);` first.
  Otherwise clang-repl writes `~/.clang-repl-history`, and on Ubuntu apport
  files a crash report of about 95 MB in `/var/crash` with a popup.
- Set `LLVM_DISABLE_SYMBOLIZATION=1`. Otherwise a crash starts
  `llvm-symbolizer`, which asks the servers of `DEBUGINFOD_URLS` and can leave
  a crash report of its own.
- Give every read a deadline. A line ending in an unclosed `{` makes
  clang-repl loop forever.
- Other sessions on this machine use clang-repl too. Never delete
  `~/.clang-repl-history`, or a clang-repl report in `/var/crash` that this
  project did not cause.

## Writing

Comments and docstrings are plain sentences that say what the code does.
State what was done in the affirmative, in few words.
