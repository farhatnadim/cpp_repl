# Why a front end

clang-repl is a real C++ JIT, but typed at directly it hangs, crashes or
misprints on everyday input. In what follows, *raw* means clang-repl alone,
fed over a pipe by [`tests/compat/harness.py`](../tests/compat/harness.py), and
*cpp-repl* the same input typed into cpp-repl.

- **Seven rows are failures of clang-repl 23:** a line ending in an open
  `{`, the two lambda rows, a bare `std::vector<int>{1, 2, 3}`, a bare call
  of a void function, a `return 3;` at top level, and a file-scope lambda
  whose init-capture is not a constant.
- **The other rows are history, or they show how cpp-repl works.**
- **The verdicts of the two lambda rows hold in the image.** Their crash comes and
  goes with the build of clang-repl, the headers, the `-std` flag and small
  changes of the input. The table under this list has the runs of 2026-12-12.
- **The column 24.0.0 is LLVM main of 2026-10-16.**
  [#30](https://github.com/farhatnadim/cpp_repl/issues/30) has the verdicts
  that changed after that day.
- **On 2026-12-01, apt.llvm.org moved to clang-repl 23.1.8.** In the image,
  the probes of 2026-12-07 gave the same verdicts.

The runs of the two lambda probes on 2026-12-12, with two builds of
clang-repl 23.1.4 from apt.llvm.org. *First* is a lambda called in a
statement, and *second* is a lambda passed to a template.

| Build of clang-repl, and headers | `-std=c++20`, as the harness sends it | `-std=gnu++26`, the default of cpp-repl |
| --- | --- | --- |
| 2026-10-14, in the image `cpp-repl:llvm23`: glibc 2.39, libstdc++ 13 | both crash | the first crashes |
| 2026-10-18, another host: glibc 2.43, libstdc++ 15 | both work | the second crashes |
| 2026-10-18, glibc 2.43, libstdc++ 13 | both work | not run |
| 2026-10-18, glibc 2.43, libstdc++ 12 | both crash | not run |

On that host, the first probe crashes at `-std=c++20` after
`#include <stdio.h>` in place of `<cstdio>`, and at `-std=gnu++26` a second
lambda statement crashes too.

<!-- compat-table -->
| Raw clang-repl | 23.1.4 | 24.0.0 | cpp-repl |
| --- | --- | --- | --- |
| A line ending in an open `{` | hangs (killed after 20 s) | hangs (killed after 20 s) | waits for the block to close |
| Two top-level range-for loops | works | works | runs each loop inside a function |
| Nested top-level `for` loops (llvm#89506) | works | works | runs the loop inside a function |
| A top-level `try`/`catch` | works | works | runs it inside a function |
| A lambda called in a top-level statement | crashes (SIGSEGV) | works | runs the statement inside a function |
| A lambda passed to a template in a top-level statement | crashes (SIGSEGV) | works | runs the statement inside a function |
| A bare `x + 1`, no semicolon | prints (int) 42 | prints (int) 42 | prints 42 |
| A bare `std::vector<int>{1, 2, 3}` | link error | link error | prints [1, 2, 3] |
| A bare call of a void function | does not run it | does not run it | runs it |
| Inline assembly, as in Eigen's matrix product | works | works | the same (a clang-repl limit) |
| An `#if` region, through an `#include`d file | works | works | sends #if regions this way |
| A dynamic initialiser in an `-include`d header | runs it | runs it | keeps the prelude free of them |
| A prompt written to a pipe | prints no prompt | prints no prompt | learns it at startup and strips it |
| The error `%lib` prints for a missing file | error: <path>: cannot open shared object file: No such file or directory | error: <path>: cannot open shared object file: No such file or directory | uses it as the end-of-output marker |
| How a parse error ends | error: Parsing failed. | error: Parsing failed. | classifies it as an error |
| `-Xcc -O2` in the JIT | __OPTIMIZE__ = 1 | __OPTIMIZE__ = 1 | -O2 on its command line |
| The JIT without `-O` | __OPTIMIZE__ undefined | __OPTIMIZE__ undefined | -O0 too; see %timeit's note |
| `-Xcc -march=native` in the JIT | __AVX2__ = 1 | __AVX2__ = 1 | --native |
| A `return 3;` at top level | crashes (SIGSEGV) | crashes (SIGSEGV) | ends the program with 3, as main() would |
| A `goto` to a label clang-repl never saw | an error | an error | the same error |
| A file-scope lambda whose init-capture is not a constant | prints f 1: the closure holds zero | prints f 1: the closure holds zero | the same (a clang-repl limit, README Limits) |
| `%help` | known | known | its own %help |
| `%undo` | works | works | replays the journal without the last input |

Probed with tests/compat/harness.py: 23.1.4 on 2026-10-16, 24.0.0 on 2026-10-16.
<!-- /compat-table -->

The way around each problem:
- **The unclosed `{`:** cpp-repl never sends an incomplete input.
- **Loops, `try` and lambdas:** cpp-repl runs these inside a function of
  their own. Lambdas at top level crash clang-repl 23 in the conditions
  above; the probes as written work on LLVM main.
- **Printing a value:** cpp-repl always calls its own printer, which is how
  class values print in every version.
- **Crash reports:** cpp-repl turns core dumps off before any library loads,
  so a crash leaves no report behind.
- **`return` at top level:** cpp-repl runs it inside a function, where it
  ends the program with its value; typed raw, it segfaults clang-repl 23
  and LLVM main of 2026-10-16.
- **A file-scope lambda's init-capture:** a limit of clang-repl that cpp-repl
  does not address yet ([#49](https://github.com/farhatnadim/cpp_repl/issues/49), [Limits](limits.md#limits)): each
  input gets a new copy of the closure, and the copy holds zero unless the
  capture is a constant.

[compare/](../compare/README.md) types one whole session into raw clang-repl
and into cpp-repl and shows both answers side by side, with the start-up
and the cost of an input measured on each clang-repl.

## Related work

| Project | What it is | Difference |
| --- | --- | --- |
| [cling](https://github.com/root-project/cling) | CERN's C++ interpreter (ROOT), on its own LLVM fork | Mature and full-featured, but it is LLVM 20 and its own build. cpp-repl uses stock clang-repl, and any of them. |
| [xeus-cpp](https://github.com/compiler-research/xeus-cpp) | A Jupyter kernel over CppInterOp and clang-repl, with a WebAssembly build | Notebooks rather than a terminal. CppInterOp supports up to LLVM 22. |
| [clang-repl-kernel](https://pypi.org/project/clang-repl-kernel/) | A Python Jupyter kernel over clang-repl | Tested with clang 18. |
