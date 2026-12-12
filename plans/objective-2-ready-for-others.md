# Plan: cpp-repl is ready for other people

The objective is
[`Objectives/2-ready-for-others/Objective.md`](../Objectives/2-ready-for-others/Objective.md).
The issue is #45. The owner approved this plan on 2026-12-12.

```
 the owner merges PR #42 ──► 38 issues: T (front page), R (release), B1 and B2 (fixes), the open defects
        │
        ▼
 PR 1  branch T-…   Objective 2 + plan + plans.csv │ README 655 ──► 143 lines │ 6 pages in docs/
                    │ the changes that the move forces │ corrections of facts │ package metadata
 PR 2  branch B1-…  a wrong path in %save, %save-cpp, %load, %lib gives one line; the session continues
 PR 3  branch B2-…  cpp-repl starts with libstdc++ 12
        │   CI on each pull request is the evidence; the owner merges each one
        ▼
 PR 4  branch R-…   make version VERSION=0.3.0 ──► merge ──► make tag at once ──► release.yml
                    ──► notes by hand ──► install test in a new container ──► scripts/smoke.sh
```

## Context

**The request (2026-12-12).** Review the code, the presentation and the
documentation, and make cpp-repl ready to be packaged and installed by other
people. The first page on GitHub must say concisely what cpp-repl does (it
addresses the present shortcomings of clang-repl), show a simple use in a few
lines, and say what still needs to be done.

**What was done in plan mode.** Four reviewers read the core, the shell, the
packaging and the documents: 78 findings. Four verifiers tried to refute 44 of
them: 29 confirmed, 14 corrected in part, 1 refuted, and 16 new findings. The
34 other ids are: 6 repeats of a checked finding, 8 facts that issue T, issue
R and #8 carry, 2 that PR 1 corrects, and 17 findings (18 ids) that go to
issue F. Three writers drafted the front page, and a judge checked each cell
against the recorded runs. Three critics then read this plan: 3 points that it
had to correct and 30 smaller ones, all corrected here.

**The verdict.**

| Area | State | What decides it |
| --- | --- | --- |
| The package and the release procedure | sound | The wheel holds exactly the 29 package files. `release.yml` tests the wheel before it publishes. Python 3.11 to 3.14 run it. Each exit status that the README promises is right. |
| The first page | not ready | The reason for cpp-repl is a clause at line 33 and a section at line 430 of 655. No section says what is not done. The first command is a Docker command. |
| The install by a stranger | not ready | The README on main describes `--mcp`, and the wheel that it installs (0.2.0) has no `--mcp`. `pip install` is refused on Ubuntu 23.04 and newer (PEP 668). The commands for clang-repl 23 are on another page. cpp-repl does not start with libstdc++ 12. No platform has a recorded smoke test. |
| The program | good for use, with defects | Two defects lose work with no clear message: a wrong path in `%save` ends cpp-repl with a traceback, and state with internal linkage starts again in each input. 29 more defects are confirmed; most concern `.cpp` files and input without a terminal. |
| The process | sound, with small gaps | No CI job runs a real `--docker` session. The notes of v0.2.0 say "installs from PyPI". The CI run of a fork waits for an approval that CONTRIBUTING.md does not name. |

**The outcome.** A visitor reads in one screen what clang-repl gets wrong and
what cpp-repl does about it, installs cpp-repl with the commands on the page,
and finds the open work. Release 0.3.0 carries what the page describes.

## Decisions

The owner gave each answer on 2026-12-12.

| Question | Answer |
| --- | --- |
| README shape | A short front page; the reference moves to `docs/` |
| First picture | A side-by-side table from recorded runs |
| Objective 2 | The agent drafts it; the owner approves it with this plan |
| Release | 0.3.0 on GitHub; PyPI is a later step |
| Code fixes before 0.3.0 | Two fixes first: 0.3.0 waits for B1 and B2, each with its issue, its specification and its pull request |
| Form of the pull requests | By hand, as #42: `make test-docker`, `make wheel-check` and `claude plugin validate` run on the owner's machine; the `make check` box stays empty and the text names #8; CI is the evidence |

## The front page: `README.md` (143 lines; 655 on main)

`README.md` of PR 1 is the page. These rules made it:

- **The first screen ends at line 48:** the reason, the table, the session.
- **Each cell of the table quotes `compare/README.md`.** The session is a run
  on clang-repl 23.1.4.
- **`scripts/check_tutorial.py` passes on the page.** The two HTML comments
  above the session make it a checked transcript.
- **The install block ran in a new `ubuntu:24.04` container on 2026-12-12**
  with the wheel of v0.2.0: clang-repl 23.1.8, pipx 1.4.3, Python 3.12.3, and
  a piped session printed `[3, 1, 2]`. pipx leaves `~/.local/bin` off the PATH
  of the same shell, so the block has `pipx ensurepath` and starts the first
  session by its path.
- **Each issue is a full link,**
  `[#N](https://github.com/farhatnadim/cpp_repl/issues/N)`, in the page and in
  the six pages of `docs/`: GitHub makes no link from `#N` in a file.
- **The `WHEEL` line names v0.2.0 in PR 1.** `make version` writes v0.3.0 in
  PR 4. From the merge of PR 4 to the end of `release.yml` (about two minutes
  after `make tag`), the page names a wheel that does not exist yet.
- **One bullet gives the command that installs the Claude Code plugin.**

## The texts on GitHub

Issue #45 carries the first two texts, and issue #46 the third.

- **The description of the repository:** "A C++ REPL for Linux: a Python front
  end that addresses the shortcomings of LLVM's clang-repl. Whole blocks,
  printed values, a replay after a crash, and profiles for Eigen, glm,
  libtorch and OpenUSD."
- **The notes of v0.2.0, one new first paragraph:** "cpp-repl 0.2.0 installs
  from the wheel on this page. PyPI has no package yet: a line below names the
  pull request that prepared the publish job."
- **The notes of v0.3.0, a first paragraph above the generated list:**
  "cpp-repl 0.3.0 installs from the wheel on this page, with pipx or uv; PyPI
  has no package yet. New since 0.2.0: `cpp-repl --mcp` serves a session to an
  MCP client. The README is a front page, and its reference is in `docs/`. A
  wrong path in `%save`, `%save-cpp`, `%load` or `%lib` keeps the session.
  cpp-repl starts with libstdc++ 12."

## The pages in `docs/` (the text moves; it is not written again)

- **Each section moves with its words.** Its links get the new paths.
- **Each page starts with one title line.** The title is new, or it is the
  heading of the first section where the two would repeat
  (`why-a-front-end.md`, `claude-code.md`). The other headings keep their
  texts and their levels, so each anchor keeps its name.
- **Line numbers are those of `README.md` on main** (`9a195fd`).

| New page | Sections of the README that it gets (lines) | Corrections in the page |
| --- | --- | --- |
| `docs/usage.md` | Using it (113-158); Files (159-191); In a script or a coding agent's loop (192-240); Speed: -O and --native (241-252), with the Eigen session and its sentence (57-70) in a fence of its own; Start-up (253-271); Speed (485-514); a new heading "In a container, and from a clone" for the Docker options, "From a clone" and the two sentences on input and colour (87-100) | A piped or `--batch` run ends at a crash with 128 + the signal (139 for SIGSEGV); the prompt and a served session replay. In input read by lines, a statement stays on one line or ends its line with the operator (#50). Without a terminal, `--docker` prints the build command; no registry has the images. The images hold the toolchain and the libraries that the tests load. |
| `docs/configuration.md` | Your project, your libraries (272-318); Profiles (319-335, the rows in full); Environment (336-351) | `std::expected` leaves the list of what libstdc++ 13 lacks. `LIBTORCH`, `CUDA_HOME` and `CUDA_PATH` join the environment table. |
| `docs/claude-code.md` | With Claude Code (352-414); The skills, for any agent (415-429) | The MCP server is in release 0.3.0 and newer. The plugin needs a `python3` on PATH that is 3.11 or newer. |
| `docs/why-a-front-end.md` | Why a front end (430-484) with the markers `<!-- compat-table -->`; Related work (612-619) | Five statements go in prose above the first marker; the text between the markers stays as the script writes it. (1) Seven rows are failures of clang-repl 23: `unclosed`, `lambda`, `lambda_arg`, `bare_class`, `bare_void`, `return_top`, `init_capture`. (2) The other rows are history or show how cpp-repl works. (3) The two lambda rows depend on the headers and on `-std`. (4) The column of LLVM main is of 2026-10-16, and #30 has its changes. (5) apt.llvm.org has 23.1.8 since 2026-12-01, with the same verdicts. In the prose under the table, "cannot lift" becomes "does not address yet (#49)". |
| `docs/limits.md` | What C++ you can type (524-539); Limits (540-577) | The locals of the `main()` of a file are globals, and a name of `std` clashes after `using namespace std;` (#51). The limit on internal linkage in full: `const` and `constexpr` are right; a dynamic initialiser reads zero and can crash; `inline auto NAME = [...]` keeps the state today. "`[n = 5]` is fine" holds for a lambda that is not `mutable`. A name declared again replays the whole journal. `<mdspan>`: libstdc++ 16 or libc++. A table "Known defects" has the defects that give a wrong result, or lose one, with no error: rows A, B, D, 1, 7, 8, 9, 10 and 12 of the issue table, each with its link. |
| `docs/development.md` | How it works (578-611); Development (620-652) | "The suite runs on clang-repl 23.1.4" becomes "on the clang-repl 23 of the image's build day". In the list of make targets, `make tutorials` names the README too, and `make compat-table` names `docs/why-a-front-end.md`. |

These parts leave, and the new page has a new text for each: the nine bullets
of the top (1-36), the first session (37-55), Install with its block and its
bullet on releases (71-86), "Where to go next" (101-112). Two more leave:
"Agents" (515-523; `bench/agents/README.md` and the table of open work have
its content) and "License" (653-655; a link in the last table).

## Changes that the move forces (PR 1)

Each change is small. Each is stated here in English, as rule 9 asks.

| File | Change |
| --- | --- |
| `Makefile`, target `compat-table` | The script writes `docs/why-a-front-end.md` in place of `README.md`. The comment names that file. |
| `tests/test_compat_scripts.py` | The test that compares the table with the results reads `docs/why-a-front-end.md`. Its name, its message and the docstring of the module name that file. |
| `scripts/compat_table.py` | The docstrings and the usage line name `docs/why-a-front-end.md`. The logic is the same: the path is its argument. |
| `tests/test_tutorials.py` | The list of checked pages is the tutorials and `README.md`, so both tests (the parse, the run) cover the session of the front page. The id of each page is its path from the root, so `README.md` and `docs/tutorials/README.md` have two names. |
| `Makefile`, targets `tutorials` and `tutorials-update` | `README.md` joins the files. `scripts/check_tutorial.py` needs no change. |
| `MANIFEST.in` (new, one line) | `prune tests`: the sdist holds what builds the wheel. Today it holds 13 test files without `conftest.py`. |
| `pyproject.toml` | The classifier for Python 3.14 joins the list (the suite runs on Python 3.14 on the machine of the review). |
| `src/cpp_repl/docker.py`, the question before a build | "(a few minutes)" becomes "(about a minute)": CI builds the image in 34 s, and the README says a minute. No test holds this text. |
| `src/cpp_repl/session.py`, the table of newer headers | The entry for `mdspan` names libstdc++ 16 and libc++ 18 (libstdc++ 14 and 15 have no `<mdspan>`), and the entry for `spanstream` names libstdc++ 12 alone (libc++ 23 has no `<spanstream>`). The test holds the `<print>` note only. |
| `src/cpp_repl/cli.py`, the text of `--help` | "(see the README)" becomes "(see docs/configuration.md)". No test holds this text. |
| `tests/sessions/features.session`, the comment of lines 1-2 | "the README" becomes "docs/limits.md", and "18, 23 and 24" becomes "23 and 24". |
| `skills/contribute-profile/SKILL.md` (step 5) and `reference/checklist.md` | A profile gets a short row in the README's "Profiles" table (what it adds, how values print, how the library is found) and its row in full in `docs/configuration.md`. The catch of a library goes to `docs/limits.md`. |
| `skills/run-cpp/SKILL.md` (section 5) | The sentence on init-captures becomes the limit on internal linkage, as `docs/limits.md` states it. One sentence says: in piped input, one statement per line, or the operator at the line end. |
| `compare/README.md` | Lines 8-9: the link goes to `../docs/why-a-front-end.md`, and "nineteen" becomes "twenty-three". Line 146 "(README)" and lines 203-204 "(README, Start-up)" name `docs/usage.md`. Line 242 names `docs/why-a-front-end.md`. Lines 103-110 wait for #30. |
| `docs/tutorials/`: `03-libraries.md` (231, 53), `README.md` (15, 21-22), `01-first-session.md` (23-25), `05-claude-code.md` (166-167) | "the README's Speed section" becomes a link to `docs/usage.md`. The two links to openusd-tutorial use `blob/main` (that repository has the branch `main` only). "`make docker`" becomes "`cpp-repl --docker`, which offers to build the image". "the README row" becomes "the rows of the README and of the documents". |
| `GOALS.md` line 20 | The line says what the README is now: a front page, with the reference in `docs/`. |
| `.github/pull_request_template.md` line 9; `.github/workflows/check.yml` line 3 (a comment) | The box says "`make check` or `make check-docker` passed locally (CI runs `make check-docker` on this pull request)". The comment names `docs/development.md`. |

Two corrections wait. Two comments of the Dockerfile say that libstdc++ 13
lacks `std::expected`, and that the base is the host's Ubuntu release, so
that the host's libraries load (lines 28-30). A change of the Dockerfile gives
it a new hash, and each image that a user built then reads as old. The
comments change with the next change of that file (#85).

**AGENTS.md, own part** (the owner enters these with the approval of this plan):

- **What this project is:** "(`pip install URL`)" becomes "(`pipx install URL`
  or `uv tool install URL`)".
- **Who writes the code:** an agent that runs `contribute-profile` writes "its
  test, golden session, example, its README row and its rows in
  `docs/configuration.md` and `docs/limits.md`".
- **Layout, row `scripts/`:** "the README's table" becomes "the table of
  `docs/why-a-front-end.md`", and `check_tutorial.py` checks "the transcripts
  of the tutorials and of the README".
- **Layout, one new row:** `docs/usage.md`, `configuration.md`,
  `claude-code.md`, `why-a-front-end.md`, `limits.md`, `development.md`: "the
  reference that the README links".
- **Commands:** `make tutorials` is "the transcripts of docs/tutorials and of
  the README against runs". `make compat-table` is "the table of
  docs/why-a-front-end.md, written between its markers".
- **A release:** one new sentence: "From the merge of the version's pull
  request to the end of the tag's workflow, the README names a wheel that does
  not exist yet: `make tag` follows the merge at once."
- **Tracking clang-repl:** the sentence on `make compat-table` names
  `docs/why-a-front-end.md`. The two sentences on the pins of the tutorials
  name the pin of the README too. Step 5 adds `docs/` to the prose that
  names 23.
- **Probing clang-repl directly,** one new bullet: "Set
  `LLVM_DISABLE_SYMBOLIZATION=1`. Otherwise a crash starts `llvm-symbolizer`,
  which asks the servers of `DEBUGINFOD_URLS` and can leave a crash report of
  its own."

## Corrections of other documents (PR 1)

| File | Correction |
| --- | --- |
| `docs/platforms.md` | The column "What to expect" becomes "Tested". Ubuntu 24.04: CI on each pull request, and the install test of this plan. Ubuntu 22.04, Windows 11 with WSL2, macOS with Docker Desktop: "not tested yet". The wheel installs with pipx or uv; pip is for a virtual environment. The smoke test names its needs: `python3-venv` and `curl`. One comment for each machine goes to issue #53. |
| `CONTRIBUTING.md` | Step 3 says what `make check` needs (clang-repl 23, uv, the `claude` command), that `make check-docker` runs the suite in the image as CI does, and that one tutorial transcript differs where clang selects a GCC other than 13 (#8). Step 4 adds: from a fork, open the pull request by hand with `Closes #N`; its first CI run waits for the approval of a maintainer. |
| `.github/ISSUE_TEMPLATE/bug.yml` | The field asks for `cpp-repl --version` (or the commit in a clone), the route of the install (wheel, plugin, clone) and the first line of `clang-repl --version`. |
| `src/cpp_repl/docker/README.md` | The first `cpp-repl --docker` at a terminal builds `cpp-repl:llvm23`: about a minute, about 250 MB to download, about 0.8 GB on disk. No registry has the images. The base is Ubuntu 24.04: a library of the host loads in it when it needs no newer glibc, libstdc++ or Python. The second tag is the point release of the build day. |

The review of the branch of PR 1 before its pull request found two more
problems, and each needs a code change: the compat table escapes only `|`
(#83), and the harness gives inline assembly a wrong text and names
clang-repl 18 in its usage line (#84). Each one waits for a pull request of
its own.

## Code fixes before 0.3.0 (PR 2 and PR 3)

**B1. A file command with a wrong path keeps the session.**

- *Requirement.* A command of the session that names a file reports a file
  that it cannot read or write in one line. The session continues. A server
  that carries the session continues to serve.
- *Specification.* In `Session.command` (`src/cpp_repl/session.py`), the
  branches `%save`, `%save-cpp`, `%load` and `%lib`, and in `_Server.where`
  (`src/cpp_repl/mcp.py`), which gives a path to the tools `run_cpp`,
  `run_cpp_file` and `save_cpp` before a command runs:
  1. One helper gives the path of a command. It expands `~` as a shell does:
     a `~` or a `~user` that has no home directory stays as typed. The four
     branches and `_Server.where` use it in place of
     `Path(...).expanduser()`, which raises `RuntimeError` for such a path.
  2. `%save` and `%save-cpp` catch `OSError` and `ValueError` from the write.
     `ValueError` has the encoding errors and a path with a NUL byte.
  3. `%load` with no argument writes its usage line, as today. With an
     argument it calls `inputs_from_file` (`src/cpp_repl/sources.py`, which
     reads the file, item 7), and it catches `OSError` and `ValueError` from
     that call. A missing file, a directory, a file that the user cannot
     read, a file that does not decode, a FIFO, a device and a socket give
     the line of item 4. The inputs run after the call, outside the catch.
  4. The line is `NAME: cannot write PATH: REASON` for `%save` and
     `%save-cpp`, and `NAME: cannot read PATH: REASON` for `%load`. PATH is
     the argument as typed. REASON is the `strerror` of the error, or its text
     when it has none, as `run_cpp_file` in `mcp.py` words it. The journal
     does not change.
  5. The command counts as a failed input: `failures` rises by one and the
     output gets `failed('error')`. A `--batch` run then ends with status 1,
     the `--json` record has the status `error`, and the MCP tool answers
     with `isError`. The `tainted` flag does not change.
  6. `%lib` changes in the helper only. clang-repl reports a library that it
     cannot load, as today.
  7. `inputs_from_file` reads its file through a new helper of
     `sources.py`, `read_regular`, which reads a regular file only and
     opens no other type of file. First the helper gets the type of the
     file with `stat`, which follows symbolic links. A directory raises
     `IsADirectoryError`, whose `strerror` is `Is a directory`. A FIFO, a
     device and a socket raise `OSError` with the text `not a regular file`,
     and the helper does not open them: a writer that waits on a FIFO
     continues to wait. Then the helper opens the file with `O_NONBLOCK`, so
     that a FIFO put in the place of the file after the `stat` does not make
     the open wait, and `fstat` checks the type of the open file again. The
     open of a socket fails with `ENXIO`, and the helper gives the same
     `OSError` for it. The read itself blocks, as `Path.read_text` reads.
     The command line tests its files with `is_file()` before it reads them
     (`src/cpp_repl/cli.py`), so its files read as before.
  8. The texts that define the exit status 1 and the `--json` status
     `error` name the file commands too: the epilog of `--help`
     (`src/cpp_repl/cli.py`), the description of the MCP tool `run_cpp`
     (`src/cpp_repl/mcp.py`), the docstring of `JsonOutput`
     (`src/cpp_repl/session.py`), `docs/usage.md`, the skill `run-cpp`
     (`skills/run-cpp/SKILL.md`) and tutorial 04
     (`docs/tutorials/04-scripts-and-agents.md`). Each one says that 1, or
     `error`, is an input that did not compile or link, a `%save`,
     `%save-cpp` or `%load` that could not write or read its file, or a
     `%lib` whose library clang-repl could not load.
- *Scope.* B1 keeps the servers for the errors of these commands. Issue 15
  ([#69](https://github.com/farhatnadim/cpp_repl/issues/69)) has the other
  exceptions of the servers, with a NUL byte in the path of `run_cpp_file`.
  B1 corrects the `%load` half of issue 13
  ([#67](https://github.com/farhatnadim/cpp_repl/issues/67)).
  [#87](https://github.com/farhatnadim/cpp_repl/issues/87) has a failed
  `%save` that leaves an existing file empty, and
  [#88](https://github.com/farhatnadim/cpp_repl/issues/88) has a `%save` to a
  FIFO and `run_cpp_file` with a FIFO or a device.
  [#90](https://github.com/farhatnadim/cpp_repl/issues/90) has a `.cpp` file
  whose quoted include is in a folder that cannot be searched, and
  [#91](https://github.com/farhatnadim/cpp_repl/issues/91) a `%lib` path that
  starts with `./`. No test and no document holds the present answers.
- *Tests.* `tests/test_session.py`, with its `make()` over the fake
  clang-repl: `%save` and `%save-cpp` into a missing directory, with a
  directory as the target, with `~nosuchuser` and with a NUL byte in
  `~user`; `%load` of a missing file, of a directory and of a file that is
  not UTF-8. Each prints one line, the journal is the same, and the next
  input runs. `%load` of a FIFO, of a device (`/dev/null`) and of a socket
  prints `not a regular file` at once: an alarm fails the test when the
  command waits 10 s. The FIFO has a writer that waits: it still waits
  after the `%load`, and a later reader gets its line. One test, beside the
  tests of `--batch` and `--json`: a `.repl` file with a failed `%save` ends
  `--batch` with status 1 and gives a `--json` record with the status
  `error`. `tests/test_mcp.py`, with its `Client`: `save_cpp` into a missing
  directory, and `save_cpp` and `run_cpp_file` with `~nosuchuser`, answer
  with `isError`, and the next call gets its answer. `run_cpp` with `%load
  /dev/stdin` answers with `isError` and `not a regular file`, and the next
  call gets its answer.
- *Amendment.* On 2026-12-12, after the review of the fix, the owner changed
  item 3 and added items 7 and 8. The review found that `%load` of a FIFO
  waited without end, that `%load /dev/stdin` made the MCP server read its
  own requests as C++, and that the texts of status 1 named a failed compile
  or link only. The same review found that a NUL byte in `~user` made the
  helper of item 1 raise `ValueError`: the tests hold that case now. The
  review of the amended fix found that the first form of item 7 opened a
  FIFO before it checked the type, so a writer that waited lost its data,
  where main only did a `stat`. It also found that a `%lib` whose library
  does not load gives the status 1 and `error` too. Items 7 and 8 have the
  corrections, inside the owner's decision: `%load` reads a regular file
  only, and the texts name each file command that could not read or write
  its file.

**B2. cpp-repl starts with libstdc++ 12.**

- *Requirement.* cpp-repl starts with each standard library that its
  clang-repl compiles against. When the user includes a standard header that
  the library lacks, cpp-repl names the header.
- *Specification.* In `src/cpp_repl/prelude/cpp_repl_std.h`, `#include
  <format>` leaves the plain list and joins the group that `__has_include`
  guards; the comment above the group names C++20 too. In `session.py`, the
  table of newer headers gets `format`: C++20, in libstdc++ 13 and libc++; its
  comment names C++20 too. `docs/limits.md` says that `std::format` needs
  libstdc++ 13 or libc++, and `docs/platforms.md` names libstdc++ 12.
- *Tests.* `tests/test_package.py`, a text test: the prelude names `<format>`
  inside a guard only. `tests/test_integration.py`, a backend test: a session
  starts with `-nostdinc++ -isystem /usr/include/c++/12 -isystem
  /usr/include/MULTIARCH/c++/12` and prints a vector. MULTIARCH is the
  directory of the host's architecture, as Python's `sysconfig` gives it
  (`x86_64-linux-gnu` on an x86-64 Debian or Ubuntu). The test skips where
  Python gives no MULTIARCH, or where one of the two directories is absent.
- *Evidence.* The image of CI has libstdc++ 13 only, so the backend test skips
  there, and `make test-docker` then shows 8 skips. The pull request records
  two runs: the owner's machine, and a `debian:12` container where apt.llvm.org has the
  suite.
- *Amendment.* On 2026-12-12, after the review of the fix, the owner changed
  the backend test: it takes the directory of the host's architecture. The
  first form of the test took the first `*-linux-gnu` directory in the order
  of the names. On a host with the headers of more than one architecture,
  that is `aarch64` or `i386` before `x86_64`.

Each fix has its issue, its branch and its pull request. Its specification is
in `plans/objective-2-ready-for-others.md`, which PR 1 puts on main first.

## Issues to file (step 2): 31 bugs and 7 tasks

- **Each title is one sentence that states the fact.** `make issue KIND=bug`
  or `KIND=task` files each one and puts it on the board.
- **A bug body has** a transcript, the cause with its file and function, a
  possible fix, the parts that a run showed and the parts that are read from
  the code, and the words "found by the review of 2026-12-12". The bodies of
  B1 and B2 have one more line: "Release 0.3.0 waits for this fix."
- **A task body has** what is true when the task is done.
- **No body holds a path of the owner's machine.**
- **The column Issue has the number that each id got on 2026-12-12.** The
  rest of this plan names the issues by their ids.

| Id | Issue | Kind | Title |
| --- | --- | --- | --- |
| T | #45 | task | The first page of the README says what cpp-repl addresses in clang-repl, shows a first session and says what remains, and its reference is in docs/. |
| R | #46 | task | cpp-repl 0.3.0 is a GitHub release whose wheel has what the README describes. |
| B1 | #47 | bug | A `%save` or `%save-cpp` to a path that cannot be written ends cpp-repl with a Python traceback, at the prompt, in a `--serve` session and in the MCP server. |
| B2 | #48 | bug | cpp-repl does not start where clang compiles against libstdc++ 12, because the standard prelude includes `<format>` without a guard. |
| A | #49 | bug | State with internal linkage starts again in each input: a `static` variable, a variable in an unnamed namespace and a closure get a new copy, and a file-scope `static std::map` that main() uses crashes. |
| B | #50 | bug | cpp-repl cuts a statement that continues on the next line when it reads lines (piped input, a `.repl` file, `--connect`, the MCP tool): `int total = a` and `+ b;` run as two inputs, and `total` gets the value of `a` with no error. |
| C | #51 | bug | A `.cpp` file with `using namespace std;` fails when a local of main() has the name of a std function or type, because cpp-repl runs the locals of main() as globals. |
| D | #52 | bug | cpp-repl loses the text that std::cout holds after `std::ios::sync_with_stdio(false)`, and what a program prints while clang-repl exits. |
| E | #53 | task | The smoke test of a release has a recorded run for each platform of docs/platforms.md. |
| F | #54 | task | The 17 findings of the review of 2026-12-12 that no verifier checked are checked, then filed or dropped. |
| 1 | #55 | bug | cpp-repl prints nothing, with no error, for a bare expression that its lexer reads as a declaration (`x < lo \|\| x > hi`, `std::numbers::pi * r`) and for a bit-field member. |
| 2 | #56 | bug | cpp-repl rebuilds the session and runs a bare expression again and again when the print attempt fails inside a template (a `volatile` variable), and `--timeout` and Ctrl-C do not stop it. |
| 3 | #57 | bug | cpp-repl sends an out-of-class definition of a static data member (`int Widget::next_id = 1;`) inside a function, where clang rejects it. |
| 4 | #58 | bug | cpp-repl cuts an `#if` region in the body of main() at each statement: the live branch is skipped and the `#else` branch runs. |
| 5 | #59 | bug | The reader of a `.cpp` file drops the definitions between main() and an out-of-class `operator=`, a function whose return type starts with `struct`, or a template with a default argument. |
| 6 | #60 | bug | A main() written as a function-try-block loses its handlers. |
| 7 | #61 | bug | An input that defines main() runs nothing and gets no note: a whole program piped in, a file named `.CPP` or `.c`, a program that starts `signed main()`. |
| 8 | #62 | bug | `%save` writes a `.repl` file that cpp-repl reads back as other inputs. |
| 9 | #63 | bug | `%save-cpp` writes a program that prints other values than the session. |
| 10 | #64 | bug | A name declared again is replaced only when it is the first name of its input: a second declaration of the input is lost without a note, and a new return type, alias, typedef or concept gets the error of clang. |
| 11 | #65 | bug | At a terminal a rebuild waits with no prompt until each std::cin read of the journal is typed again, and Ctrl-C has no effect while it waits. |
| 12 | #66 | bug | cpp-repl drops or acts on program output that reads like a clang diagnostic, a crash trace or one of its own marks. |
| 13 | #67 | bug | A source that starts with a UTF-8 byte order mark fails on its first line, and a source with a byte that is not UTF-8 ends cpp-repl with a traceback. |
| 14 | #68 | bug | A `std::views::filter` view, `std::stack`, `std::queue`, `std::priority_queue` and an element of `std::vector<bool>` print as a type name. |
| 15 | #69 | bug | The MCP server and the `--serve` server end on an exception that their request loop does not expect, and the session is lost. |
| 16 | #70 | bug | cpp-repl keeps the whole output of a running input in memory: a loop that prints without end takes the MCP server to 8 GB in 60 s. |
| 17 | #71 | bug | `cpp-repl --docker -p eigen` stops on a host that has no Eigen, although the image has Eigen. |
| 18 | #72 | bug | `bin/cpp-repl` ends with a tomllib traceback where python3 is older than 3.11. |
| 19 | #73 | bug | A state directory that exists and is read-only ends cpp-repl with a traceback and exit 1, and `--json` records the input as ok. |
| 20 | #74 | bug | A malformed `cpp-repl.toml` or `compile_commands.json` ends cpp-repl with a traceback and exit 1. |
| 21 | #75 | bug | cpp-repl and `tests/compat/harness.py` leave the symbolizer of LLVM on: where `DEBUGINFOD_URLS` is set, a crash waits for the symbolizer, which probably asks the network and can leave a crash report. |
| 22 | #76 | bug | A `return` inside an `#if` region crashes clang-repl, because cpp-repl sends the region as it is. |
| 23 | #77 | bug | The note of an enum declared again says that its enumerators are gone when the new enum declares them again. |
| 24 | #78 | bug | cpp-repl accepts a negative `--timeout`, and each input then ends as an input that ran past the limit. |
| 25 | #79 | bug | A program that prints a character that the locale cannot encode ends cpp-repl with a traceback. |
| 26 | #80 | task | A CI job runs a session through `cpp-repl --docker`. |
| 27 | #81 | task | `release.yml` installs clang-repl with three tries, and fails when wheel-check runs no session. |
| 28 | #82 | task | main has a development version after each release, so that a clone and a wheel do not both say 0.3.0. |

**The 17 findings of issue F,** in the words of its body. Core: the body of
main() runs as its file is read; a backslash at a line end inside a string
gains a space; notes and stderr go to stdout in `--batch -q`; rebuilds that are
not necessary. Shell: the owner rule follows symbolic links; the helper
compiler and the preload are not checked; the precompiled header is blamed for
another failure; clang-repl stays after a killed cpp-repl; `--serve` runs on
after its client left; the Docker messages and options; the first message and
the range of Python versions. Packaging: mounts with SELinux and Podman; the
hardening before PyPI; the host name and local paths in tracked results; the
metadata and the page on PyPI; project files and settings (`.gemini/`, the
wiki, SECURITY.md, a changelog). Documents: the open items of GOALS.md.

One comment goes to #4: the lambda crash depends on the headers and on `-std`,
so the report upstream needs a reproducer that names both.

## Sequence

1. **After the merge of #42:** update main. Delete the branch of #41 on the owner's machine.
   Delete the four local branches 16, 18, 20 and 22: their pull requests 17,
   19, 21 and 23 are merged (rule 10).
2. **File the 38 issues** with `make issue`, and the comment on #4. Write the
   description of the repository and the first paragraph of the notes of
   v0.2.0.
3. **PR 1** on `gh issue develop 45 --checkout`. Each commit says what is now
   true, passes `make test`, and names its files (no `git add -A`):
   (a) `Objectives/2-ready-for-others/Objective.md`,
   `plans/objective-2-ready-for-others.md` (the requirements and
   specifications of this plan, with no path of the owner's machine) and `plans.csv`
   (the row of objective 2; the row of objective 1 gets `yes` and the commit
   of #42 on main);
   (b) the six pages, the README, and each change of the move that a test or
   a make target reads (the compat table, the list of checked pages);
   (c) the other changes of the move, and the AGENTS.md lines;
   (d) the corrections of the other documents, and the package metadata.
   Then the checks, and the pull request.
4. **PR 2 and PR 3,** one branch for each of B1 and B2, after PR 1 is on main.
5. **PR 4** on `gh issue develop 46 --checkout`: `make version VERSION=0.3.0`,
   and GOALS.md gets the line of v0.3.0.
6. **After the merge of PR 4:** `make tag` on main at once. When `release.yml`
   is green: the first paragraph of the notes of v0.3.0, the install test with
   the URL of the wheel, `scripts/smoke.sh` on the owner's machine (Ubuntu 26.04),
   and its summary as a comment in #53.
7. **After each merge:** delete the local branch (rule 10). The first pull
   request after the release writes `yes` and the commit `release: 0.3.0` of
   main in the row of objective 2, as PR 1 does for objective 1.
8. **Remove the crash report** that a raw probe of the review left on the
   machine of the review.

## Verification

| Check | Passes when |
| --- | --- |
| `make test`, at each commit | each unit test passes; no clang-repl is necessary |
| `make test-docker` | the suite passes in `cpp-repl:llvm23`, as in CI: 547 tests and the new ones; 7 skip (torch and usd), and 8 from PR 3 |
| `make wheel-check` and `claude plugin validate .` | the wheel installs and runs a session; the manifests are valid |
| `make tutorials` | the README and the tutorials say ok; where clang selects GCC 15, tutorial 04 differs (#8) |
| `make compat-table` then `git diff --exit-code docs/why-a-front-end.md` | the table is current, and `README.md` has no marker |
| Links | each relative link and each anchor of each tracked `.md` file has its target (a script of ten lines over `git ls-files '*.md'`, run from a scratch directory) |
| `wc -l README.md`; the rendered page (`gh api` with the HTML media type) | 143 lines; the table has six rows and each `<br>` is a line break |
| `uv build`, then the list of the sdist | no file under `tests/`; the wheel has the 29 package files |
| The small files | `bug.yml` loads as YAML; `plans.csv` has its header and two rows; the diff of the shared block of AGENTS.md against main is empty |
| The texts on GitHub | `gh repo view --json description` and `gh release view` show the texts of this plan |
| B1 | the transcripts of its issue print one line each, and the next input prints its value; through the MCP server, `save_cpp` into a missing directory and `run_cpp_file` with `~nosuchuser` answer `isError`, and the next call gets its answer |
| B2 | the session starts with the headers of libstdc++ 12 on the owner's machine; a `debian:12` container with clang-repl 23 starts it too, where apt.llvm.org has the suite |
| The install block, as written, in a new `ubuntu:24.04` container | The container gets `sudo`, `wget` and `ca-certificates` first, as a desktop has them. `cpp-repl --version` prints the version, and a piped session prints `[3, 1, 2]`. A second run uses `pipx install uv` and `uv tool install $WHEEL`. |
| CI on each pull request | `check` and `package` pass |
| After the tag | `release.yml` is green; the release has the wheel and the sdist; `scripts/smoke.sh` prints ok or skipped for each step |
