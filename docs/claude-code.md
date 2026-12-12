# With Claude Code

This repository is also a [Claude Code](https://claude.com/claude-code)
plugin. Its skills and its MCP server run C++ for an agent, and its skills
add a library to cpp-repl:

```
/plugin marketplace add farhatnadim/cpp_repl
/plugin install cpp-repl@cpp-repl
```

The same from a shell: `claude plugin install cpp-repl --marketplace
farhatnadim/cpp_repl`. `claude plugin marketplace update cpp-repl`, then
`claude plugin update cpp-repl@cpp-repl`, brings in a newer one.

| Skill | What it does |
| --- | --- |
| `/cpp-repl:run-cpp` | Runs C++ without a build and reads what it prints: what a call returns, a `.cpp` file's `main()` and its variables afterwards, a snippet's errors, a statement's timing. It picks the project's launcher, its `cpp-repl.toml` or a built-in profile, and runs cpp-repl without the prompt, which waits for a terminal an agent does not have. |
| `/cpp-repl:add-library NAME` | Writes `.cpp-repl/NAME.toml`, a prelude with printers, and an example. Then checks them: the prelude compiles, the session starts, every input runs, the shared libraries are really used, and a `%save-cpp` of the example builds and prints the same. |
| `/cpp-repl:add-printer` | Makes a type print well: a readable display on its own, and one line inside a list. |
| `/cpp-repl:contribute-profile NAME` | In a clone of this repository, turns a working profile into a built-in `-p NAME`, with its tests. The `glm` profile was made this way. |

The plugin also declares an MCP server, `cpp-repl --mcp`, with the tools
`run_cpp`, `run_cpp_file`, `save_cpp` and `reset_session`: Claude Code calls
cpp-repl directly, in one session that stays for the conversation, and the
run-cpp skill says when. Any MCP client runs the same command
([An MCP tool](usage.md#in-a-script-or-a-coding-agents-loop)). The MCP
server is in release 0.3.0 and newer.

Asking in words works too, as in "let me try OpenCV in cpp-repl". The skill
hands back one command:

```
$ cpp-repl -c .cpp-repl/opencv.toml
c++> cv::Mat img = cv::Mat::zeros(480, 640, CV_8UC3);
c++> cv::circle(img, {320, 240}, 100, {0, 0, 255}, cv::FILLED);
c++> img
Mat 480×640 8UC3
  (0, 0, 0)  (0, 0, 0)  (0, 0, 0)  ...  (0, 0, 0)  (0, 0, 0)  (0, 0, 0)
  (0, 0, 0)  (0, 0, 0)  (0, 0, 0)  ...  (0, 0, 0)  (0, 0, 0)  (0, 0, 0)
  (0, 0, 0)  (0, 0, 0)  (0, 0, 0)  ...  (0, 0, 0)  (0, 0, 0)  (0, 0, 0)
        ...        ...        ...  ...        ...        ...        ...
  (0, 0, 0)  (0, 0, 0)  (0, 0, 0)  ...  (0, 0, 0)  (0, 0, 0)  (0, 0, 0)
  (0, 0, 0)  (0, 0, 0)  (0, 0, 0)  ...  (0, 0, 0)  (0, 0, 0)  (0, 0, 0)
  (0, 0, 0)  (0, 0, 0)  (0, 0, 0)  ...  (0, 0, 0)  (0, 0, 0)  (0, 0, 0)
c++> img.at<cv::Vec3b>(240, 320)
[0, 0, 255]
c++> cv::Mat gray;
c++> cv::cvtColor(img, gray, cv::COLOR_BGR2GRAY);
c++> cv::countNonZero(gray)
31417
```

- **cpp-repl comes with it.** The plugin puts its `bin/` on Claude Code's
  PATH, so `cpp-repl` runs as it is. It still needs a clang-repl 23 or
  newer, or Docker, and a `python3` on PATH that is 3.11 or newer.
- **The profile stays in your project,** in `.cpp-repl/`. Nothing is written
  to the plugin.
- **Contributors load their own clone** with `claude --plugin-dir .`, with
  the installed copy turned off in `.claude/settings.local.json`
  (`{"enabledPlugins": {"cpp-repl@cpp-repl": false}}`).
- **[Tutorial 05](tutorials/05-claude-code.md)** walks through each
  skill with replies from real runs.

### The skills, for any agent

Each skill is a directory under [skills/](../skills/): its `SKILL.md` is the
procedure, `reference/` the detail it points at, `scripts/` what it runs
and `templates/` what it starts from. They are Markdown and Python, so an
agent without the plugin reads them the same way, and
[AGENTS.md](../AGENTS.md) says how any agent runs cpp-repl.

| Skill | Read | Run |
| --- | --- | --- |
| [run-cpp](../skills/run-cpp/SKILL.md) | which command fits, one run, a program then its variables, reading the result, handing code back, the rules | `cpp-repl` with inputs piped in, `--batch`, `--serve` and `--connect` |
| [add-library](../skills/add-library/SKILL.md) | eight steps from the toolchain to the report; `reference/resolve.md` for what `resolve` found, `troubleshooting.md` by the check's hints, `docker.md` for a derived image | `scripts/probe_library.py` (`env`, `find`, `resolve`, `image`, `symbol`) and `scripts/check_profile.py`; the `templates/` the files start from |
| [add-printer](../skills/add-printer/SKILL.md) | which printer to write; `reference/contract.md` for how cpp-repl prints a value, `patterns.md` for Eigen, OpenUSD, OpenCV, glm and enums worked through | add-library's `check_profile.py` again |
| [contribute-profile](../skills/contribute-profile/SKILL.md) | the steps to a built-in `-p NAME`; `reference/checklist.md` for every file touched, `discovery.md` for how a profile finds its library | `make check`; the `templates/` for the module, the test and the golden session |
