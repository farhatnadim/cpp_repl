# Contributing

Changes land through GitHub, the same way for everyone, the author included.

1. **An issue first.** Open one from the forms (bug, feature or task), or
   with `make issue`; it goes onto the project board. The title is one
   sentence that states the fact.
2. **A branch per issue.** With push access, `gh issue develop N --checkout`
   makes it, named `N-slug` and linked to the issue; from a fork, any name.
3. **`make check` before the pull request.** It needs clang-repl 23 or
   newer, uv and the `claude` command, and it runs every test, the wheel and
   `claude plugin validate`. `make check-docker` runs the suite in the image,
   as CI does. Where clang selects a GCC other than 13, one tutorial
   transcript differs ([#8](https://github.com/farhatnadim/cpp_repl/issues/8)).
   CI runs the suite on the pull request, and that run is the one that
   counts.
4. **A pull request that closes the issue.** `Closes #N` in its description,
   or CI fails it; `make pr` does steps 3 and 4 for a branch named `N-slug`.
   From a fork, open the pull request by hand, with `Closes #N`; its first CI
   run waits for the approval of a maintainer.
   Merges are rebases: keep commits that each say what they changed, as
   `<area>: <what is now true>`, like the history around them.

[AGENTS.md](AGENTS.md) has the layout, the commands and the rule in full.
