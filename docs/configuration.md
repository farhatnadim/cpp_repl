# Configuration

## Your project, your libraries

Compiler flags go to clang as they are: `-I`, `-isystem`, `-iquote`,
`-idirafter`, `-D`, `-U`, `-O0` to `-O3`, `-std=`, `-stdlib=libc++`,
`-include FILE` (a prelude of your own), `-march=`, `-f...`, `-W...`, `-g`,
`-pthread`, the sysroot and toolchain flags; `-fsanitize` is refused, since
the JIT cannot run sanitised code. Shared libraries load with `--lib PATH`,
or with `-l NAME` and `-L DIR`, found as the linker finds them. With
`-stdlib=libc++`, cpp-repl loads libc++'s runtime first; the images carry
it, and with it the C++23 library (`std::println`, `std::mdspan`) that
libstdc++ 13 lacks.

```sh
cpp-repl -I include -DFAST=1 -L build -l mylib -O2
cpp-repl --compile-commands build      # flags as your build compiles: -I, -D, -std, -m, -include
```

From `compile_commands.json`, cpp-repl takes the flags of the entry for the
file you load, or the first entry: include directories, definitions, the
standard, `-stdlib=`, sysroot and toolchain, `-m` flags, the `-f` flags that
change the language, a forced `-include` as a prelude, and its `-W` flags,
`-Werror` apart. The optimisation level stays the REPL's own.

A `cpp-repl.toml` in the working directory, or any directory above it, says
the same once for a project. It is a build file: its `libs` load and its
`prelude` runs at startup, so one owned by another user is left alone, with
a note. `-c FILE` reads another; paths in it are relative to the file, and a
key that takes a list takes one string too:

```toml
std = "c++23"
include = ["include", "third_party/fmt/include"]
defines = ["FAST=1"]
flags = ["-O2", "-march=native"]
libs = ["build/libmylib.so"]
prelude = ["tools/repl_prelude.h"]   # -include'd into every session
profiles = ["eigen"]
compile_commands = "build"
pch = false                          # start from the headers; true, the default, precompiles them once
```

The precedence, from lowest to highest: profiles, `compile_commands.json`,
`cpp-repl.toml`, `-c` files, the command line. Without a `-std`, the session
compiles as the newest standard its clang knows (gnu++26 from clang 17);
C++20 is the floor, and a lower `-std` is raised. Headers that use what
C++26 removed (OpenCV 4.6) compile with `std = "gnu++20"`.

### Profiles

| Profile | What it adds |
| --- | --- |
| `-p eigen` | `<Eigen/Dense>`, found through `EIGEN_ROOT`, pkg-config or the usual places. A matrix prints with its shape; past 10 rows or columns, only the first and last three. A comma initialiser (`m << 1, 2, 3`) prints the matrix it filled; quaternions, angle-axis rotations and transforms print too. |
| `-p glm` | `<glm/glm.hpp>` with the matrix-transform and quaternion extensions, found through `GLM_ROOT`, pkg-config or the usual prefixes. A vector prints as `vec3(1, 2, 3)`, a quaternion as `quat(w, x, y, z)`, a matrix as its rows. |
| `-p torch` | libtorch, PyTorch's C++ API: `<torch/torch.h>`, its libraries, and the GPU when the install has CUDA (`torch::cuda::is_available()`). A tensor prints as libtorch prints it, values then `[ CUDAFloatType{2,3} ]`; past a thousand elements, its first and last values. An error prints the first line of `c10::Error`'s message, and `repl::thrown()` holds the backtrace. The install is found through `TORCH_ROOT` (the libtorch zip, or a pip install's `site-packages/torch`), then the active virtual environment, then the Python running cpp-repl (a `uv tool install`'s own Python has no torch: set `TORCH_ROOT`, or activate the venv). |
| `-p usd` | OpenUSD's libraries and `using namespace pxr`. A stage prints its usda; a prim its type, properties and children; an attribute its value and time samples. `tree(stage)` prints the hierarchy. The install is found through the `CMakeCache.txt` next to `compile_commands.json`, then `USD_ROOT` or `PXR_ROOT`, then the usual places. The profile asks for C++20, since OpenUSD's headers do not build as C++23 or later; a `-std` of yours still wins. |

A profile of your own is a `cpp-repl.toml`-style file, loaded with `-c`;
the [add-library skill](claude-code.md) writes one. To make your types
print, give them a non-member `operator<<` in their own namespace; cpp-repl
finds one typed after the type first printed, in a list too. For a display
of more than one line, specialise `repl::Show<T>`; for one line inside a
list, `repl::Put<T>`. See `src/cpp_repl/prelude/cpp_repl.h`, and
`src/cpp_repl/profiles/eigen/cpp_repl_eigen.h` for an example.

### Environment

| Variable | What it does |
| --- | --- |
| `CPP_REPL_CLANG_REPL` | the clang-repl to run, before the newest found (`--clang-repl` wins) |
| `CPP_REPL_IMAGE` | the image `--docker` runs (`--image` wins) |
| `CPP_REPL_TRACES=1` | keep LLVM's stack trace when clang-repl crashes; by default cpp-repl reports the crash in one line |
| `NO_COLOR` | no colour, as `--no-color` |
| `XDG_STATE_HOME` | where the state directory goes: `$XDG_STATE_HOME/cpp-repl`, default `~/.local/state/cpp-repl`. It holds the prompt's history, the completion cache, the precompiled preludes (`pch/`), the preload library, the patched TBB headers of `-p usd`, each session's input files, `--docker`'s home, and the `home` and `tmp` the code sees. One that cannot be created stops the start with exit 2. One that exists and is read-only ends cpp-repl with a traceback and exit 1 at the first input ([#73](https://github.com/farhatnadim/cpp_repl/issues/73)). Point it at a writable directory |
| `LIBRARY_PATH` | directories `-l NAME` looks in, after `-L` |
| `USD_ROOT` or `PXR_ROOT`, `EIGEN_ROOT` or `EIGEN3_INCLUDE_DIR`, `GLM_ROOT`, `TORCH_ROOT` or `LIBTORCH` | where a profile's library is, before pkg-config and the usual places |
| `CUDA_HOME` or `CUDA_PATH` | where `-p torch` finds the CUDA headers, before `/usr/local/cuda` |

The code's own `HOME` and `TMPDIR` are the state directory's `home` and
`tmp`, where clang-repl's line history and a library's fatal-error stacks
go; `LD_PRELOAD` is not passed on.
