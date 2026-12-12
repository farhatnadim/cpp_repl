# How cpp-repl works, and its development

## How it works

- **[`lexer.py`](../src/cpp_repl/lexer.py)** finds where inputs and statements
  end, and decides what clang-repl gets: control flow, lambda statements and
  expression statements inside a function of their own, where a `return`
  ends the program and an exception is caught; declarations at file scope;
  each input through a temporary file and an `#include`, after a `#line`
  directive, at its source's lines and columns; a bare expression through
  `repl::print_expr`.
- **[`backend.py`](../src/cpp_repl/backend.py)** runs clang-repl over a pipe.
  After each input it sends `%lib` of a path that cannot exist; the error
  clang-repl prints marks where the input's output ends. At startup it
  learns the marker's text and any prompt.
- **[`session.py`](../src/cpp_repl/session.py)** journals the inputs that
  worked and, after a crash, a Ctrl-C, a link failure, `%undo` or a name
  declared again, replays them into a spare clang-repl started in advance.
- **[`diagnostics.py`](../src/cpp_repl/diagnostics.py)** filters what clang
  prints: brief or full.
- **[`server.py`](../src/cpp_repl/server.py)** is `--serve` and `--connect`.
- **[`mcp.py`](../src/cpp_repl/mcp.py)** is `--mcp`: the session served to an
  MCP client on stdin and stdout. The plugin declares it.
- **[`pch.py`](../src/cpp_repl/pch.py)** precompiles the preludes once per
  configuration, and **[`preload.py`](../src/cpp_repl/preload.py)** loads the
  session's libraries into clang-repl as it starts, core dumps off first.
- **[`prelude/cpp_repl.h`](../src/cpp_repl/prelude/cpp_repl.h)** is the C++
  every session starts from: `show`, `Show<T>`/`Put<T>`, `keep` and
  `timeit`. Profiles add their own headers.

cpp-repl began as `repl/usd-repl` in
[openusd-tutorial](https://github.com/farhatnadim/openusd-tutorial), a REPL
for learning OpenUSD's C++ API, and that launcher now runs cpp-repl's usd
profile; `scripts/parity.py` checks that cpp-repl runs the tutorial's 20
lessons as their compiled programs do.

## Development

```sh
make check         # before a pull request: every test against the host's clang-repl (23 or newer), the wheel, then claude plugin validate
make check-docker  # the same inside cpp-repl:llvm23, built first: what CI runs
make test          # unit and fake-backend tests: no clang-repl needed
make test-host     # every test against the host's clang-repl
make test-docker   # every test inside cpp-repl:llvm23 (make docker first)
make wheel-check   # build the wheel with uv and run cpp-repl from it
make tutorials     # the transcripts of docs/tutorials and of the README against runs (make tutorials-update rewrites them)
make parity        # openusd-tutorial's lessons through cpp-repl -p usd and compiled, diffed
make compat        # probe the host's clang-repl; make compat-docker for the images; make compat-table for the table of docs/why-a-front-end.md
make track         # what track.yml runs weekly: the snapshot image, the suite and the probes in it, the probes diffed
make bench-quick   # a 3-minute benchmark run (make docker-bench first)
make version VERSION=x.y.z   # on an issue branch: set the version, then make pr
make tag           # on main after the merge: tag vX.Y.Z and push it; release.yml makes the GitHub release
claude plugin validate .                                 # the plugin and its skills
evals/headless.py --case yaml-cpp                        # one skill eval, headless (real model calls)
```

The suite runs on the clang-repl 23 of the image's build day (`make test-docker`) and the 24 snapshot
(`make test-snapshot`): unit tests, a fake clang-repl that prints prompts,
splits its output and crashes on cue, golden transcripts, and integration
tests for crashes, Ctrl-C, link failures and `%save-cpp` round trips.
[`track.yml`](../.github/workflows/track.yml) runs it every Monday against
clang-repl's snapshot and release, with the compat probes, and files an
issue when a verdict, a test or apt.llvm.org's newest major changes.

Changes land by pull request from an issue on the project board;
[CONTRIBUTING.md](../CONTRIBUTING.md) has the steps, and [AGENTS.md](../AGENTS.md)
the layout, the commands, the release steps and how to probe clang-repl
safely.
