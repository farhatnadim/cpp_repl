# Using cpp-repl

## Using it

```
c++> std::vector<int> v{5, 3, 8};
c++> std::sort(v.begin(), v.end());
c++> v
[3, 5, 8]
c++> for (int x : v) {
...>   std::cout << x * x << ' ';
...> }
9 25 64
c++> std::map<std::string, int>{{"one", 1}, {"two", 2}}
{"one": 1, "two": 2}
```

- **Enter** runs the input once it is complete; **Esc then Enter** runs a
  block as it stands. A pasted block can mix `#include` lines and code, and
  if it ends in a bare expression, its value prints.
- **Tab** completes names from every header the preludes include and the
  session's own names. **Ctrl-R** searches the history.
- **Ctrl-C** stops a running input and rebuilds the session without it.
- **A `return N;`** ends the program as `main()`'s return does, and an
  exception nothing catches as `abort()` would; the prompt says so and goes
  on.

| Command | What it does |
| --- | --- |
| `%undo` | drop the last input (the session is replayed without it) |
| `%restart`, `%reset` | rebuild from the journal; start again, empty |
| `%journal` | list the inputs so far |
| `%save FILE`, `%save-cpp FILE` | the journal as a `.repl` file, or as a C++ program |
| `%load FILE` | run a C++ source or a `.repl` file |
| `%lib PATH` | load a shared library |
| `%time INPUT` | run INPUT, then print its wall time and how long the code itself ran, compiling apart |
| `%timeit INPUT` | time INPUT in a loop, as IPython does |
| `%flags` | the session's flags, preludes and libraries |
| `%help`, `%quit` | |

The other options: `--cwd DIR` is the session's working directory, where
quoted includes are looked for and the program's files land; `--no-config`
leaves any `cpp-repl.toml` unread; `--clang-repl PATH` names the clang-repl
to run (default `$CPP_REPL_CLANG_REPL`, then the newest found);
`--build-dir DIR` is `--compile-commands DIR`; `--no-pch` starts from the
prelude headers rather than the precompiled header of them
([Start-up](#start-up)).

### Files

```sh
cpp-repl prog.cpp            # run prog.cpp's main(), then keep the prompt (on a terminal)
cpp-repl --batch prog.cpp    # run it and exit, with the program's exit status
cpp-repl --emit prog.cpp     # print the inputs prog.cpp becomes
cpp-repl a.repl              # a session saved with %save
```

A C++ source becomes inputs: each `#include`, `#define`, `#if` region and
file-scope declaration is one, and `main()`'s body runs one statement at a
time after everything else in the file, as in the compiled program, where
the globals are initialised before `main()` too. Its `argc` and `argv` get
stand-in values. A `return` in `main()` ends the program with its value, and
the files named after it do not run: `[main returned 0: more.repl not run]`.
Quoted includes next to the source are found, and `CPP_REPL` is defined, so
a source can tell where it runs.

Each input reaches clang at its own line and column, so an error names the
place in the file, `prog.cpp:12:5`, and so do `__FILE__` and `__LINE__`. The
code reads cpp-repl's stdin, as the compiled program would:
`cpp-repl --batch prog.cpp < input.txt`.

`%save-cpp FILE` writes the session as a program: includes and definitions
at file scope, the rest in `main()`, bare expressions as `show(...)` calls. A
variable that a function or lambda typed later uses stays a global, as it
was at the prompt, and the file says which. Build it with the session's own
flags:

```sh
clang++ $(cpp-repl -p eigen -O2 --cflags) saved.cpp $(cpp-repl -p eigen -O2 --libs)
```

### In a script or a coding agent's loop

```sh
cpp-repl <<'EOF'                               # inputs piped in: each echoed, then its output
std::vector<int> v{3, 1, 2};
std::ranges::sort(v);
v
EOF
cpp-repl --batch -q --timeout 30 prog.cpp      # what prog prints, and its errors; -q leaves out the echo
cpp-repl --batch --json prog.cpp               # a JSON object per input
cpp-repl --serve repl.sock -p eigen &          # a session that stays: --connect runs files, or stdin, in it
cpp-repl --connect repl.sock -q --fresh prog.cpp
echo 'm.rows()' | cpp-repl --connect repl.sock
cpp-repl --mcp                                 # an MCP server on stdin and stdout, as the plugin runs it (0.3.0 and newer)
```

- **Errors are brief** with `--batch` or input piped in: each input's first
  error with its notes, carets only in your code, no include chains, three
  missing symbols demangled. A `std::sort` of a type with no `operator<`
  costs 10 lines instead of 238. `--diagnostics full` shows everything.
- **The exit status is the program's:** `main()`'s return, `exit(N)`'s N, or
  128 + the signal that killed it (139 for a segfault, 134 for `abort()` and
  an uncaught exception); else 130 after Ctrl-C, 124 after a `--timeout`, 1
  when an input failed to compile or link, a `%save`, `%save-cpp` or `%load`
  could not write or read its file, or a `%lib` could not load its library,
  0 otherwise; 2 when cpp-repl could not start. A malformed `cpp-repl.toml`
  or `compile_commands.json` can give a traceback and 1
  ([#74](https://github.com/farhatnadim/cpp_repl/issues/74)).
  `--stop-on-error` stops at the first failure.
- **A crash ends a piped or `--batch` run** with 128 + the signal, as it
  ends a compiled program. The prompt replays the journal and goes on. In a
  served session, the `--connect` run that crashed ends with the same status,
  and the next run finds the session restored.
- **Piped input, a `.repl` file, `--connect` and `run_cpp` read lines,** and
  a line that ends a complete statement is one input. Keep a statement on one
  line, or end its line with the operator: `int total = a +`, then `b;`
  ([#50](https://github.com/farhatnadim/cpp_repl/issues/50)).
- **`--json`** writes one object per input: `input`, `file`, `line`,
  `status` (`ok`, `error`, `link`, `crash`, `exit`, `stuck`, `timeout`,
  `interrupted`, `exception`), `seconds`, `run_seconds`, `output`, `notes`
  and `returned`; between inputs, `{"output": TEXT}` or `{"note": TEXT}`; a
  last line `{"exit": N, "inputs": N, "failures": N, "skipped": N}`.
- **A session that stays.** `--serve SOCKET` keeps a session running, its
  profiles loaded, and `--connect SOCKET [FILE...]` runs in it in 0.07 s,
  against about half a second for a new cpp-repl. Names carry over from run
  to run, and a `return` from `main()` ends only that run, so a program's
  variables can be read after it. `--fresh` runs in an empty session, in the
  spare the server keeps warm. The flags, profiles and libraries are the
  server's; `--connect` takes `--timeout`, `--stop-on-error`,
  `--diagnostics`, `-q`, `--json` and `--fresh`. `%quit` stops the server.
- **An MCP tool, in release 0.3.0 and newer.** `--mcp` serves the session to
  a [Model Context Protocol](https://modelcontextprotocol.io) client on stdin
  and stdout, with the tools `run_cpp`, `run_cpp_file`, `save_cpp` and
  `reset_session`. A result is the transcript a piped run prints, and
  `isError` marks a failed input. The session stays between calls, as with
  `--serve`. The Claude Code plugin declares this server.

[Tutorial 04](tutorials/04-scripts-and-agents.md) shows each with its
output, and the [run-cpp skill](../skills/run-cpp/SKILL.md) says the same for
an agent.

### Speed: -O and --native

The JIT compiles at **-O0** unless asked otherwise: quick to compile, and
about 300 times slower to run on Eigen's matrix product. `-O2` or `-O3`
turns the optimiser on, and `--native` (`-march=native`) lets it use AVX and
FMA. With both, code typed at the prompt runs as fast as clang++'s
([Speed](#speed)); `%timeit` says which level is in use.

```sh
cpp-repl -p eigen -O3 --native
```

```
$ cpp-repl --docker -p eigen -O3 --native
c++> Eigen::Matrix2d m{{1, 2}, {3, 4}};
c++> m * m.inverse()
Matrix<double> 2×2
    1    0
    0    1
c++> Eigen::MatrixXd A = Eigen::MatrixXd::Random(1024, 1024), B = Eigen::MatrixXd::Random(1024, 1024);
c++> Eigen::MatrixXd C(1024, 1024);
c++> %timeit C.noalias() = A * B;
34.6 ms ± 440 µs per loop (mean ± std. dev. of 7 runs, 10 loops each; JIT at -O3)
```

That product is 64 GFLOP/s on one core of a Ryzen 9 5950X, the same as
clang++ -O3 makes of it.

### Start-up

The first start of a configuration precompiles the prelude headers, with the
clang++ beside clang-repl, into `~/.local/state/cpp-repl/pch/`; every start
after that loads them. On clang-repl 23.1.4:

| Start, inside the image | From the headers | Precompiled | The first start |
| --- | ---: | ---: | ---: |
| the standard preludes | about 2 s | 0.53 s | 2.2 s |
| `-p usd` | 4.8 s | 1.05 s | 5.6 s |
| `-p torch`, on the host, the CUDA context included | 12 s | 3.5 s | 15 s |

A configuration is the clang-repl, the flags, the preludes' contents and the
libraries; an entry unused for a month goes, and `rm -r
~/.local/state/cpp-repl/pch` is always safe. A header that changed is
noticed by clang, and the entry is rebuilt once. `%flags` names the
precompiled header in use, or why there is none; `--no-pch`, or `pch =
false` in a `cpp-repl.toml`, starts from the headers.

## Speed

How fast does C++ typed at the prompt run, against native C++ and NumPy?
The workload is a dense matrix product of n × n doubles: the same Eigen
source compiled by clang++ 23, typed into cpp-repl over clang-repl 23, and
as a kernel compiled ahead of time and called from the REPL; NumPy with
OpenBLAS. Three rounds, pinned cores, validity checks on every result, and
hypotheses written down before the first run. Everything is in
[bench/](../bench/README.md).

![GFLOP/s against n](../bench/results/nadim-Alienware-Aurora-Ryzen-Edition-llvm23-20261014-0125Z-gflops.png)

| One thread, n = 1024 | GFLOP/s |
| --- | ---: |
| Eigen, compiled by clang++ -O3 -march=native | 64.0 |
| Eigen typed into cpp-repl -O3 --native | 64.4 |
| cpp-repl calling a kernel compiled ahead of time | 63.1 |
| NumPy (OpenBLAS) | 60.7 |
| cpp-repl with no flags (-O0) | 0.2 |

- **Tuned, the JIT is the compiler.** With `-O3 --native`, Eigen at the
  prompt runs at 0.98–1.02 of native at every size from 32 to 3072, and
  OpenMP inside the JIT at 0.97–1.00 of native with 16 threads.
- **Untuned, it is about 300× slower.** The default is -O0, and leaving out
  `--native` costs almost two thirds of the speed.
- **What the REPL costs is compile time, not run time.** Cold start to the
  first product: 3.2 s, against 2.5 s to compile and run natively. In a
  running session, calling the kernel again costs 0.08 s, and a new product
  expression 0.72 s to compile.

## In a container, and from a clone

- **Docker.** `--docker` mounts the directory it runs in, the session's
  working directory, the package and whatever your configuration reads, each
  at its own path, so paths mean the same inside the container and out.
  `--image TAG` picks another image (default `$CPP_REPL_IMAGE`, then
  `cpp-repl:llvm23`), `--mount DIR` mounts more, and `--dry-run` prints the
  `docker run` command. The images hold the toolchain and the libraries that
  the tests load, with clang-repl 23 from apt.llvm.org, LLVM's development
  snapshot (`make docker-snapshot`), or a build from any llvm-project ref
  (`make docker-src`, not built yet:
  [#3](https://github.com/farhatnadim/cpp_repl/issues/3));
  [src/cpp_repl/docker/README.md](../src/cpp_repl/docker/README.md) has them.
  The first `--docker` at a terminal offers to build `cpp-repl:llvm23` on
  your machine; without a terminal, it prints the build command. No registry
  has the images.
- **From a clone,** `bin/cpp-repl` runs the checkout as it is, and
  `uv run cpp-repl` runs it through uv's own environment.

Input goes through prompt_toolkit, with highlighting as you type, and output
is coloured (`--no-color` or `NO_COLOR=1` turns it off).
