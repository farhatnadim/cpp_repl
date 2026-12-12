# Docker images

`Dockerfile` holds the toolchain images cpp-repl runs in. The images contain no
cpp-repl code: `cpp-repl --docker` mounts the installed package, or the
checkout it runs from, at its own path, read-only unless it is the working
directory, so an image only changes when the toolchain does.

The first `cpp-repl --docker` at a terminal offers to build `cpp-repl:llvm23`
from this Dockerfile: about a minute and about 250 MB to download on a fast
connection, and about 0.8 GB on disk. Without a terminal, it prints the build
command. No registry has the images.

| Target | Tag | What it adds |
| --- | --- | --- |
| `base` | — | ubuntu:24.04, Python 3.12, prompt_toolkit, Pygments, pytest, libstdc++ 13, Eigen 3.4.0, glm 0.9.9.8, spdlog 1.12, CMake 3.28 with make, libpython3.12 |
| `apt` | `cpp-repl:llvm23`, and `cpp-repl:llvm23.X.Y` with the point release of the build day | `clang-23` and `clang-tools-23` (clang-repl) from apt.llvm.org, with `libc++-23-dev` and `libc++abi-23-dev` for `-stdlib=libc++` |
| `bench` | `cpp-repl:bench-llvm23` | `apt` plus libomp, g++-13, a venv at `/opt/bench-venv` with NumPy (OpenBLAS wheel), threadpoolctl and matplotlib, and Eigen 5.0.1 at `$EIGEN5_ROOT` (`/opt/eigen-5.0.1`) |
| `snapshot` | `cpp-repl:llvm-snapshot` | clang and clang-repl from apt.llvm.org's development snapshot (LLVM main; 24 in October 2026), with its libc++ |
| `src` | `cpp-repl:llvm-src-<ref>` | clang and clang-repl built from llvm-project at `LLVM_REF` (default `llvmorg-23.1.3`); no libc++ |

In every image `clang`, `clang++` and `clang-repl` resolve without a version
suffix. `/etc/cpp-repl-llvm-version` records the package version (or the git
ref) and `clang-repl --version`.

## Building

The directory is the whole build context; nothing is copied into the images.
It ships inside the package, so `cpp-repl --docker` from an install builds
`cpp-repl:llvmN` itself and prints the command for the other images.

```sh
SHA=$(sha256sum src/cpp_repl/docker/Dockerfile | cut -d' ' -f1)
docker build --target apt      --build-arg DOCKERFILE_SHA=$SHA -t cpp-repl:llvm23        src/cpp_repl/docker/
docker build --target bench    --build-arg DOCKERFILE_SHA=$SHA -t cpp-repl:bench-llvm23  src/cpp_repl/docker/
docker build --target snapshot --build-arg DOCKERFILE_SHA=$SHA -t cpp-repl:llvm-snapshot src/cpp_repl/docker/
docker build --target src      --build-arg DOCKERFILE_SHA=$SHA --build-arg LLVM_REF=llvmorg-23.1.3 \
             -t cpp-repl:llvm-src-llvmorg-23.1.3 src/cpp_repl/docker/
```

`make docker`, `make docker-bench`, `make docker-snapshot` and `make docker-src`
run the same commands. `DOCKERFILE_SHA` lands in the label
`io.cpp-repl.dockerfile-sha256`, so `cpp-repl --docker` can tell an image built
from an older Dockerfile. `LLVM_MAJOR` (default 23; the Makefile calls it `LLVM`) picks another
apt.llvm.org release for `apt` and `bench`: 23 or newer, since cpp-repl refuses an older
clang-repl.

Every instruction works with the legacy builder, which `docker build` uses when
buildx is not installed. The legacy builder runs every stage that precedes
`--target`, so the stages go from cheapest to most expensive: `apt` and
`bench` never build `snapshot` or `src`. With buildx installed
(`sudo apt install docker-buildx`), only the stages a target needs are built.

## Times and sizes

On a Ryzen 9 5950X with a fast connection:

| Target | Build | Size |
| --- | --- | --- |
| `apt` | under a minute | 711 MB |
| `bench` | a few minutes | 1.03 GB |
| `snapshot` | under a minute | 702 MB |
| `src` | an estimate: 30–60 minutes of all cores, about 25 GB of build cache; not built yet | — |

## Notes

- The base is Ubuntu 24.04. A library built on the host, such as an OpenUSD
  install linking `libpython3.12` and libstdc++, loads in the container,
  mounted at its own path, when it needs no newer glibc, libstdc++ or Python
  than the image has.
- clang picks GCC 13's installation (`Selected GCC installation:
  /usr/lib/gcc/x86_64-linux-gnu/13`) in `apt` and `snapshot`, since `clang-N`
  depends on `libstdc++-13-dev`.
- The bench venv uses NumPy from PyPI because Ubuntu's `python3-numpy` uses
  the reference BLAS. `threadpoolctl` reports OpenBLAS with the `Haswell`
  kernels on Zen 3.
- Eigen 5 names itself in `EIGEN_VERSION_STRING` ("5.0.1"). Its
  `EIGEN_WORLD/MAJOR/MINOR_VERSION` macros read 3.5.0.
