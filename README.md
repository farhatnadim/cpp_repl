# cpp-repl

cpp-repl is a C++ REPL for Linux: a Python front end over
[clang-repl](https://clang.llvm.org/docs/ClangRepl.html), the C++ interpreter
that comes with LLVM. On everyday input, clang-repl 23 alone hangs, crashes,
or prints an address in place of a value. **cpp-repl addresses the present
shortcomings of clang-repl:** it reads whole blocks, prints values, and
replays the session after a crash.

<!-- The rows are rows 18, 9, 21, 29, 24 and 26 of compare/README.md. The text of row 9 is in row 35, and "v is still" is row 27. -->
| You type | clang-repl 23.1.4 alone | cpp-repl on the same clang-repl |
| --- | --- | --- |
| `for (int i : v) {`<br>`  std::cout << i << std::endl;`<br>`}` | 20 lines of errors, then it hangs; the session is lost | `3`<br>`1`<br>`2` |
| `v`, a `std::vector<int>` | its type and an address: `(std::vector<int, std::allocator<int> > &) @0x…` | `[3, 1, 2]` |
| `[] { std::cout << "lambda" << std::endl; }();` | crashes (SIGSEGV); the session is lost | `lambda` |
| `int x = 1;` after `int x = 42;` | `error: redefinition of 'x'` | `[x redefined: 24 inputs replayed]` |
| `std::stoi("abc")` | `terminate called after throwing an instance of 'std::invalid_argument'`; the session is lost | `[uncaught exception: std::invalid_argument: stoi]`; the session continues |
| `*p0 = 42;`, where `p0` is a null pointer | crashes (SIGSEGV); the session is lost | `[clang-repl crashed (SIGSEGV): restored 25 inputs]`; `v` is still `[3, 1, 2]` |

Both columns are [recorded runs](compare/README.md) of one session of 35
inputs. clang-repl 23.1.4 ran in a container with `-std=gnu++26`, the default
of cpp-repl, and got its input through a pipe: it printed its line for `v` at
exit, and it lost the session five times.

**cpp-repl runs the first five rows in one session.** Type C++ as you do
inside `main()`. The standard library needs no `#include`.

<!-- clang-repl: 23 -->
<!-- check: session -->
```
$ cpp-repl
c++> std::vector<int> v{3, 1, 2};
c++> for (int i : v) {
...>   std::cout << i << std::endl;
...> }
3
1
2
c++> v
[3, 1, 2]
c++> [] { std::cout << "lambda" << std::endl; }();
lambda
c++> int x = 42;
c++> int x = 1;
[x redefined: 4 inputs replayed]
c++> std::stoi("abc")
[uncaught exception: std::invalid_argument: stoi]
```

- **After a crash, the prompt [replays the session](docs/tutorials/01-first-session.md#a-crash-costs-a-replay).**
  The sixth row shows its note, and each variable has its value again. A
  piped run or a `--batch` run ends at a crash, as a compiled program does.
- **A program runs without a build.** `cpp-repl prog.cpp` runs `main()` one
  statement at a time, and `%save-cpp` writes a session as a program.
- **Scripts and agents run it without a terminal.** They use `--batch`,
  `--json`, a session that stays, the Claude Code plugin, or an MCP server
  (release 0.3.0 and newer).
- **The JIT compiles at `-O0` by default.** `-O3 --native` gives the speed of
  clang++: Eigen's matrix product runs at 64 GFLOP/s on one core of a Ryzen 9
  5950X, against 0.2 GFLOP/s at `-O0` ([bench/](bench/README.md)).

## Install

cpp-repl runs on Linux with Python 3.11 or newer. It needs clang-repl 23 or
newer, or Docker. On Windows, use WSL2. On macOS, use Docker Desktop: that
route is still to be confirmed ([docs/platforms.md](docs/platforms.md)).

```sh
# Ubuntu 24.04: clang-repl 23 from apt.llvm.org, and pipx
. /etc/os-release
wget -qO- https://apt.llvm.org/llvm-snapshot.gpg.key | sudo tee /etc/apt/keyrings/apt.llvm.org.asc > /dev/null
echo "deb [signed-by=/etc/apt/keyrings/apt.llvm.org.asc] https://apt.llvm.org/$VERSION_CODENAME/ llvm-toolchain-$VERSION_CODENAME-23 main" | sudo tee /etc/apt/sources.list.d/apt.llvm.org.list
sudo apt update && sudo apt install clang-23 clang-tools-23 pipx

WHEEL=https://github.com/farhatnadim/cpp_repl/releases/download/v0.2.0/cpp_repl-0.2.0-py3-none-any.whl
pipx install $WHEEL    # or: uv tool install $WHEEL
pipx ensurepath        # once: a new shell then finds cpp-repl in ~/.local/bin
~/.local/bin/cpp-repl  # the prompt; the first start takes a few seconds
```

- **With no clang-repl 23, `cpp-repl --docker` runs the session in a container.**
  Its first run at a terminal offers to build the image on your machine: about
  a minute, and about 0.8 GB on disk. No registry has the image.
- **Each [release](https://github.com/farhatnadim/cpp_repl/releases) from v0.2.0 has the wheel, and PyPI has no package yet.**
  `pip install $WHEEL` is for a virtual environment: Ubuntu 23.04 and newer
  and Debian 12 and newer refuse pip in the system Python.
- **The Claude Code plugin installs with one command:**
  `claude plugin install cpp-repl --marketplace farhatnadim/cpp_repl` ([docs/claude-code.md](docs/claude-code.md)).

## Profiles

| Profile | What it adds |
| --- | --- |
| `-p eigen` | `<Eigen/Dense>`. A matrix prints with its shape. `EIGEN_ROOT` or pkg-config finds it. |
| `-p glm` | `<glm/glm.hpp>` with the matrix-transform and quaternion extensions. A vector prints as `vec3(1, 2, 3)`. `GLM_ROOT` or pkg-config finds it. |
| `-p torch` | libtorch, the C++ API of PyTorch, with the GPU when the install has CUDA. A tensor prints as libtorch prints it. `TORCH_ROOT` or the active virtual environment finds it. |
| `-p usd` | The OpenUSD libraries and `using namespace pxr`, compiled as C++20. A stage prints its usda. `USD_ROOT` or `PXR_ROOT` finds it. |

Each profile needs its library on the machine. For your project or another
library, see [docs/configuration.md](docs/configuration.md).

## Limits

- **A variable typed at the prompt is a global,** and so is a local of the
  `main()` of a file. Its name can clash with a library name: `int index = 3;`
  fails, and after `using namespace std;` a use of `count` is ambiguous.
- **State with internal linkage starts again in each input:** a `static`
  variable, a variable in an unnamed namespace, the state of a `mutable`
  lambda. After `static int n = 0;` and `++n;`, `n` prints 0. An init-capture
  that is not a constant holds zero: the `v` of `[v = base]`. It is a limit
  of clang-repl that cpp-repl does not address yet ([#49](https://github.com/farhatnadim/cpp_repl/issues/49)). A plain global keeps
  its value.
- **A lambda typed at the prompt reads a global at each call.** cpp-repl
  removes the capture of a global and tells you.
- **A replay runs each earlier input again, side effects included.** After a
  crash or a name declared again, an input that wrote a file writes it again.
- **[docs/limits.md](docs/limits.md) has every limit,** and the C++ that you can type.

## What still needs to be done

Today cpp-repl installs from a wheel on GitHub, on Linux. CI runs its tests
with clang-repl 23 on Ubuntu 24.04. This work is open:

| Work | State |
| --- | --- |
| The defects that the review of 2026-12-12 found | Each confirmed defect is an [open bug](https://github.com/farhatnadim/cpp_repl/issues?q=is%3Aissue+is%3Aopen+label%3Abug). The first ones: state with internal linkage ([#49](https://github.com/farhatnadim/cpp_repl/issues/49)), a statement on two lines in piped input ([#50](https://github.com/farhatnadim/cpp_repl/issues/50)), the locals of the `main()` of a file ([#51](https://github.com/farhatnadim/cpp_repl/issues/51)), and the text that a program prints as it exits ([#52](https://github.com/farhatnadim/cpp_repl/issues/52)). [#54](https://github.com/farhatnadim/cpp_repl/issues/54) has the findings that wait for a check. |
| A package on PyPI | The release workflow has the publish job. It runs when pypi.org has the trusted publisher and the repository variable `PYPI_PUBLISH` is `true`. |
| Other machines | Issue [#53](https://github.com/farhatnadim/cpp_repl/issues/53) records the runs of the smoke test, `scripts/smoke.sh`. Ubuntu 22.04, Windows with WSL2 and macOS with Docker Desktop have no run yet. [docs/platforms.md](docs/platforms.md#what-a-macos-port-needs) lists what a native macOS port needs. |
| A Jupyter kernel and the agents benchmark | A kernel over the session is still to write ([#5](https://github.com/farhatnadim/cpp_repl/issues/5)). The harness of the benchmark is ready, and its trials are still to run ([#24](https://github.com/farhatnadim/cpp_repl/issues/24), [bench/agents/](bench/agents/README.md)). |
| The skill evals and the source image | `evals/headless.py` runs the evals, and their run under `claude plugin eval` is still to do ([#2](https://github.com/farhatnadim/cpp_repl/issues/2)). The Dockerfile stage for LLVM source is written, and its first build is still to do ([#3](https://github.com/farhatnadim/cpp_repl/issues/3)). |
| clang-repl upstream | The report of the clang-repl 23 lambda crash is still to do ([#4](https://github.com/farhatnadim/cpp_repl/issues/4)). LLVM main now reads a block after an open `{`: four probe verdicts changed, and the recorded results are still to update ([#30](https://github.com/farhatnadim/cpp_repl/issues/30)). |

## Where to go next

| Page | What it holds |
| --- | --- |
| `cpp-repl --help`, `%help` | each option; each command of the prompt |
| [docs/tutorials/](docs/tutorials/README.md), [examples/](examples/) | six tutorials of a few minutes each; one session for each profile |
| [docs/usage.md](docs/usage.md), [docs/claude-code.md](docs/claude-code.md) | the keys and `%` commands of the prompt, files and programs, scripts and agents, `-O` and `--native`, start-up times; the Claude Code plugin, its four skills and its MCP server |
| [docs/configuration.md](docs/configuration.md) | compiler flags, `compile_commands.json`, `cpp-repl.toml`, the profiles in full, the environment variables |
| [docs/why-a-front-end.md](docs/why-a-front-end.md), [compare/](compare/README.md) | 23 probes of clang-repl 23 and of LLVM main, the way around each problem, related work; one session in both, with its costs |
| [docs/limits.md](docs/limits.md), [docs/platforms.md](docs/platforms.md) | the C++ that you can type and every limit; where cpp-repl runs, and the smoke test of a release |
| [docs/development.md](docs/development.md), [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md), [LICENSE](LICENSE) | how it works inside and the make targets; how a change lands; the MIT license |
