# What you can type, and the limits

## What C++ you can type

The C++20 language and the C++23 language where the clang has it, the
standard library of C++20 without an `#include` (containers, ranges and
views, `std::format`, `std::variant`, `std::thread`, `std::chrono`,
`std::span`), and an uncaught exception, a `return` from `main()`, `exit()`
and a crash, each ending the program as it does compiled. Every construct
was typed into cpp-repl on clang-repl 23.1.4 and the 24 snapshot with the
same result (`tests/sessions/features.session` holds the transcript).

What a version lacks is the standard library's: `<format>` needs
libstdc++ 13 or libc++, `<print>` libstdc++ 14 or libc++, `<mdspan>`
libstdc++ 16 or libc++ (`cpp-repl --docker -stdlib=libc++`), `<flat_map>`
libstdc++ 15 or libc++ 20, `<generator>` libstdc++ 14, and cpp-repl says so
when an `#include` of them fails. `import std;` has no module file in any of
them, and cpp-repl says so.

## Limits

- **Variables typed at the prompt are globals,** and so are the locals of
  the `main()` of a file. A name can clash with a C library function:
  `int index = 3;` fails. After `using namespace std;`, a local of `main()`
  named `count` makes each use of `count` ambiguous ([#51](https://github.com/farhatnadim/cpp_repl/issues/51)). A lambda at file scope can
  neither name a global in its capture list nor have a capture-default, so
  `[x]`, `[&x]`, `[=]` and `[&]` go, cpp-repl says so, and the lambda reads
  the global as it is when called.
- **State with internal linkage starts again in each input** ([#49](https://github.com/farhatnadim/cpp_repl/issues/49)).
  clang-repl gives each input that names it a new copy of a file-scope
  `static` variable, a variable in an unnamed namespace, a variable of an
  unnamed struct type and a closure. With a constant initialiser, the copy
  starts from its first value: after `static int n = 0;` and `++n;`, `n`
  prints 0, and a `mutable` lambda counts 1, 1, 1. With a dynamic
  initialiser, the copy reads zero bytes: `static std::mt19937 rng(42); rng()`
  gives 0, a file-scope `static std::map` reads as empty, and an insert into
  it crashes. An init-capture that is not a constant holds zero: the `v` of
  `auto f = [v = base](int x) { return v + x; };`. In a file, cpp-repl sends
  the locals of `main()` as file-scope declarations, so a `static` local and
  a `mutable` lambda of `main()` start again too.
- **These keep their state:** a plain global, an `inline` or `thread_local`
  variable, a variable in a named namespace, a `std::function` that holds the
  lambda, and any lambda inside a function. `const` and `constexpr` values
  are right. `inline auto f = [v = base](int x) { return v + x; };` gives
  the right `v` today, and `[n = 5]` is right in a lambda that is not
  `mutable`.
- **Rebuilding replays the journal,** file writes and other side effects
  included; declaring a name again replays the whole journal.
- **Code that reads file descriptor 0 itself,** with `read(0, ...)` or
  `/dev/stdin`, reads what cpp-repl sends clang-repl. `stdin` and `std::cin`
  read the program's input.
- **An input with a backslash line splice outside a directive goes as one
  line,** and so does `%timeit`'s, and its errors name `input_line_N`.
- **An exception thrown by a file-scope declaration's initialiser** (`auto
  x = parse("bad");`) is named and still ends the session, which is
  rebuilt; one thrown by a statement is caught and named, unless the
  statement starts with a macro's name (`TF_DEFINE_PRIVATE_TOKENS(...)`),
  which runs at file scope since it may declare something.
- **`[clang-repl crashed (SIGSEGV)]` covers both the program and the
  compiler crashing.**
- **The prelude's global names** are `show` and `keep` (`timeit` and the
  rest live in `repl::`): a variable of your own named `keep` fails.
- **The first start of a configuration takes a few seconds,** precompiling
  the preludes ([Start-up](usage.md#start-up)); after that about half a second.
  `--no-pch`, and a clang-repl with no clang++ beside it, parse the preludes
  at every start: about 2 s, and OpenUSD adds 3 s. Docker adds about 0.15 s.
- **Your headers must compile with your clang-repl.** OpenUSD's do not build
  as C++23 or later, so the `usd` profile compiles as C++20, and reads a
  patched copy of TBB 2020's headers, which clang 20 and newer reject.
- **C++20 is the floor.** The default is the newest standard the clang knows.

## Known defects

These defects give a wrong result, or lose one, with no error. Each one has
its issue.

| Issue | What happens |
| --- | --- |
| [#49](https://github.com/farhatnadim/cpp_repl/issues/49) | State with internal linkage starts again in each input. |
| [#50](https://github.com/farhatnadim/cpp_repl/issues/50) | In input read by lines, a statement on two lines runs as two inputs: `int total = a` and `+ b;` give `total` the value of `a`. |
| [#52](https://github.com/farhatnadim/cpp_repl/issues/52) | The text that `std::cout` holds after `std::ios::sync_with_stdio(false)` is lost, and so is what a program prints while clang-repl exits. |
| [#55](https://github.com/farhatnadim/cpp_repl/issues/55) | A bare expression that the lexer reads as a declaration prints nothing: `x < lo \|\| x > hi`, `std::numbers::pi * r`. |
| [#61](https://github.com/farhatnadim/cpp_repl/issues/61) | An input that defines `main()` runs nothing: a whole program piped in, a file named `.CPP` or `.c`, a program that starts `signed main()`. |
| [#62](https://github.com/farhatnadim/cpp_repl/issues/62) | `%save` writes a `.repl` file that cpp-repl reads back as other inputs. |
| [#63](https://github.com/farhatnadim/cpp_repl/issues/63) | `%save-cpp` writes a program that prints other values than the session. |
| [#64](https://github.com/farhatnadim/cpp_repl/issues/64) | When the first name of an input is declared again, the other names of that input can go without a note: after `int a = 1; int b = 2;` and `double a = 1.5;`, `b` is undeclared. |
| [#66](https://github.com/farhatnadim/cpp_repl/issues/66) | Program output that reads like a clang diagnostic, a crash trace or a mark of cpp-repl is dropped or acted on. |
