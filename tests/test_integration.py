"""cpp-repl against a real clang-repl: CPP_REPL_CLANG_REPL, or the newest on
PATH. Skipped when there is none.

Golden sessions (tests/sessions/*.session) are transcripts: cpp-repl --batch
runs their inputs and must print them back. CPP_REPL_UPDATE_GOLDEN=1 rewrites
them from what this clang-repl prints (check the diff, then put back any
<any> lines it replaced)."""

import io
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import sysconfig
import time
from pathlib import Path

import pytest

from conftest import CLANG_REPL, clang_repl_major, needs_clang_repl, sibling_clangxx
from cpp_repl.config import Config, ConfigError, Options
from cpp_repl.session import Output, Session

ROOT = Path(__file__).resolve().parent.parent
CPP_REPL = ROOT / 'bin' / 'cpp-repl'
SESSIONS = sorted((ROOT / 'tests' / 'sessions').glob('*.session'))

# A transcript is compared as the tutorials' are (scripts/check_tutorial.py).
sys.path.insert(0, str(ROOT / 'scripts'))
from check_tutorial import inputs_of, matches  # noqa: E402

pytestmark = [pytest.mark.backend, needs_clang_repl]


def run_cpp_repl(args, cwd, timeout=600, stdin=None):
    """cpp-repl's result; stdin is the text it reads, or none."""
    env = dict(os.environ, NO_COLOR='1', CPP_REPL_CLANG_REPL=CLANG_REPL)
    return subprocess.run([sys.executable, str(CPP_REPL), *args], cwd=cwd, capture_output=True, text=True,
                          timeout=timeout, env=env, input=stdin,
                          stdin=subprocess.DEVNULL if stdin is None else None)


# -- golden sessions ----------------------------------------------------------

def read_session(path):
    """(header {key: value}, header text, transcript)."""
    header, head_lines = {}, []
    lines = path.read_text().split('\n')
    while lines and lines[0].startswith('#') and not re.match(r'#(include|define|if|pragma)', lines[0]):
        line = lines.pop(0)
        head_lines.append(line)
        key, sep, value = line[1:].partition(':')
        if sep and key.strip() in ('args', 'requires'):
            header[key.strip()] = value.strip()
    return header, '\n'.join(head_lines), '\n'.join(lines)


def unmet(requires):
    """Why a session cannot run here, or None."""
    for item in filter(None, (r.strip() for r in requires.split(','))):
        m = re.fullmatch(r'llvm>=(\d+)', item)
        if m and clang_repl_major() < int(m.group(1)):
            return f'needs clang-repl {m.group(1)} or newer'
        m = re.fullmatch(r'profile=(\w+)', item)
        if m:
            try:
                Config(Options(profiles=[m.group(1)], no_config=True), backend=False)
            except ConfigError as e:
                return str(e)
    return None


@pytest.mark.parametrize('path', SESSIONS, ids=lambda p: p.stem)
def test_golden_session(path, tmp_path):
    header, head, transcript = read_session(path)
    reason = unmet(header.get('requires', ''))
    if reason:
        pytest.skip(reason)
    args = shlex.split(header.get('args', ''))
    if 'profile=' in header.get('requires', ''):
        # A library's own headers may not compile with this clang-repl: that
        # is a skip.
        empty = tmp_path / 'empty.repl'
        empty.write_text('')
        start = run_cpp_repl([*args, '--batch', '--no-color', str(empty)], tmp_path)
        if 'clang-repl failed to start' in start.stderr:
            first = next((line for line in start.stderr.splitlines() if 'error:' in line), start.stderr)
            pytest.skip(f'the profile does not start with this clang-repl: {first.strip()}')
    prompt = 'usd> ' if '-p usd' in header.get('args', '') else 'c++> '
    inputs = inputs_of(transcript, prompt, '.' * (len(prompt) - 2) + '> ')
    script = tmp_path / f'{path.stem}.repl'
    script.write_text('\n'.join(inputs) + '\n')
    result = run_cpp_repl([*args, '--batch', '--no-color', str(script)], tmp_path)
    actual = result.stdout + result.stderr
    if os.environ.get('CPP_REPL_UPDATE_GOLDEN') == '1':
        path.write_text(head + '\n' + actual)
        return
    assert matches(transcript, actual), f'{path.name} differs:\n{actual}'


EXAMPLES = sorted((ROOT / 'examples').glob('*.repl'))


@pytest.mark.parametrize('path', EXAMPLES, ids=lambda p: p.stem)
def test_example_sessions_run(path, tmp_path):
    """Each examples/NAME.repl runs under its profile with no error. A
    `// requires:` line in the example says what it needs, as a golden's
    header does."""
    profile = None if path.stem == 'stl' else path.stem
    requires = re.findall(r'^// requires: (.*)$', path.read_text(), re.M)
    if profile:
        requires.append(f'profile={profile}')
    reason = unmet(', '.join(requires))
    if reason:
        pytest.skip(reason)
    args = ['-p', profile] if profile else []
    if profile:
        empty = tmp_path / 'empty.repl'
        empty.write_text('')
        start = run_cpp_repl([*args, '--no-config', '--batch', '--no-color', str(empty)], tmp_path)
        if 'clang-repl failed to start' in start.stderr:
            pytest.skip('the profile does not start with this clang-repl')
    result = run_cpp_repl([*args, '--no-config', '--batch', '--no-color', str(path)], tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'error:' not in result.stdout and 'crashed' not in result.stdout
    # A bare expression taken for a declaration runs as a statement and
    # prints nothing; clang's -Wunused-result is the only sign, as it was
    # for stl.repl's `groups["odd"].size()`.
    assert 'warning:' not in result.stdout, result.stdout
    if path.stem == 'stl':
        assert '\nc++> groups["odd"].size()\n3\n' in result.stdout


# -- recovery, against the real thing ----------------------------------------

def make_session(tmp_path, **options):
    cfg = Config(Options(cwd=tmp_path, no_config=True, clang_repl=CLANG_REPL, **options))
    stream = io.StringIO()
    return Session(cfg, tmp_path, batch=False, out=Output(stream)), stream


@pytest.fixture
def session(tmp_path):
    s, stream = make_session(tmp_path)
    yield s, stream
    s.close()


# -- the precompiled header, against the real thing ---------------------------

needs_clangxx = pytest.mark.skipif(not sibling_clangxx(), reason='no clang++ beside clang-repl: no precompiled header')


@needs_clangxx
def test_what_the_precompiled_header_defines_links(session):
    """Inline functions and inline variables whose definitions come from the
    PCH, which clang-repl 18 never emitted (Symbols not found): an always_inline
    function, std::numbers::pi bound to a reference, synth-three-way and the
    ranges' customisation point objects."""
    s, stream = session
    assert s.cfg.pch and s.cfg.pch.pch.is_file() and f'pch:         {s.cfg.pch.pch}' in s.describe_flags()
    for text, value in (('std::atomic_thread_fence(std::memory_order_seq_cst);', None),
                        ('std::max(std::numbers::pi, 1.0)', '3.141592653589793'),
                        ('std::vector<int>{1, 2} < std::vector<int>{1, 3}', 'true'),
                        ('std::ranges::size(std::views::iota(1, 5) | std::views::take(3))', '3')):
        assert s.run_input(text), stream.getvalue()
        assert value is None or stream.getvalue().endswith(value + '\n')


def test_a_prelude_s_initialiser_calls_into_a_library(tmp_path):
    """clang-repl 23 runs a prelude's dynamic initialisers as it starts, as
    OpenUSD's call into libusd_python: the session's libraries are loaded by
    then (preload.py)."""
    if not sibling_clangxx():
        pytest.skip('no clang++ to build the library with')
    (tmp_path / 'answer.cpp').write_text('int answer() { return 42; }\n')
    built = subprocess.run([sibling_clangxx(), '-shared', '-fPIC', 'answer.cpp', '-o', 'libanswer.so'], cwd=tmp_path,
                           capture_output=True, text=True)
    assert built.returncode == 0, built.stderr
    (tmp_path / 'uses.h').write_text('int answer();\ninline int cached = answer();\n')
    (tmp_path / 'p.toml').write_text('prelude = ["uses.h"]\nlibs = ["libanswer.so"]\n')
    (tmp_path / 'p.repl').write_text('cached\n')
    done = run_cpp_repl(['--no-config', '-c', 'p.toml', '--batch', '-q', 'p.repl'], tmp_path)
    assert done.returncode == 0 and done.stdout == '42\n', done.stdout + done.stderr


@needs_clangxx
def test_a_changed_header_rebuilds_the_precompiled_header(tmp_path):
    """A header a prelude includes changes: clang says the PCH is out of
    date (the prelude itself changing makes a new entry instead), and the
    session rebuilds it once. A touch alone changes nothing: the files are
    checked by content. -fpch-validate-input-files-content is clang's."""
    inner = tmp_path / 'inner.h'
    inner.write_text('inline int answer() { return 41; }\n')
    (tmp_path / 'own.h').write_text('#include "inner.h"\n')
    (tmp_path / 'own.toml').write_text('prelude = ["own.h"]\n')

    def run():
        s, stream = make_session(tmp_path, configs=[str(tmp_path / 'own.toml')])
        try:
            assert s.cfg.pch and s.run_input('answer()')
            return stream.getvalue()
        finally:
            s.close()

    assert run().endswith('41\n')
    os.utime(inner, (time.time() + 5,) * 2)
    out = run()
    assert out.endswith('41\n') and 'precompiled header' not in out
    inner.write_text('inline int answer() { return 42; }\n')
    out = run()
    assert '[the precompiled header did not load: rebuilt]' in out and out.endswith('42\n')


MULTIARCH = sysconfig.get_config_var('MULTIARCH') or ''   # x86_64-linux-gnu on an x86-64 Debian or Ubuntu
LIBSTDCXX_12 = [Path('/usr/include/c++/12'), Path('/usr/include') / MULTIARCH / 'c++/12']


@pytest.mark.skipif(not MULTIARCH or not all(d.is_dir() for d in LIBSTDCXX_12),
                    reason='no headers of libstdc++ 12 for the architecture of this host')
def test_a_session_starts_with_libstdcxx_12(tmp_path):
    """The headers of libstdc++ 12 have no <format>: the session starts with
    them, and a vector prints."""
    flags = ['-nostdinc++', '-isystem', str(LIBSTDCXX_12[0]), '-isystem', str(LIBSTDCXX_12[1])]
    done = run_cpp_repl(['--no-config', *flags], tmp_path, stdin='std::vector<int> v{3, 1, 2};\nv\n')
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.endswith('c++> v\n[3, 1, 2]\n'), done.stdout + done.stderr


def test_no_pch_starts_from_the_headers(tmp_path):
    prog = tmp_path / 'prog.cpp'
    prog.write_text('#include <cstdio>\nint main() { std::puts("hi"); }\n')
    done = run_cpp_repl(['--no-config', '--no-pch', '--batch', '-q', str(prog)], tmp_path)
    assert done.returncode == 0 and done.stdout == 'hi\n'


# -- recovery ------------------------------------------------------------------

def test_a_crash_costs_nothing(session):
    s, stream = session
    assert s.run_input('int a = 41;')
    s.run_input('*(volatile int *)nullptr = 1;')
    assert 'restored 1 input' in stream.getvalue()
    assert s.run_input('a + 1')
    assert stream.getvalue().endswith('42\n')


def test_ctrl_c_stops_an_endless_loop(session):
    s, stream = session
    assert s.run_input('int a = 7;')

    def interrupt(signum, frame):
        raise KeyboardInterrupt

    previous = signal.signal(signal.SIGALRM, interrupt)
    try:
        signal.setitimer(signal.ITIMER_REAL, 1.0)
        s.run_input('while (true) {}')
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
    assert '[interrupted: restored 1 input]' in stream.getvalue()
    assert s.run_input('a')
    assert stream.getvalue().endswith('7\n')


def test_an_uncaught_exception_is_named_and_the_session_goes_on(session):
    s, stream = session
    assert s.run_input('int a = 41;')
    first = s.backend.proc.pid
    assert s.run_input('std::stoi("abc");')
    assert stream.getvalue().endswith('[uncaught exception: std::invalid_argument: stoi]\n')
    assert s.run_input('std::vector<int>().at(3)')        # a bare expression, thrown while printing
    assert '[uncaught exception: std::out_of_range: vector::_M_range_check' in stream.getvalue()
    assert s.run_input('throw 7;')
    assert stream.getvalue().endswith('[uncaught exception: int]\n')
    assert s.backend.proc.pid == first                   # no restart: the session is as it was
    assert s.run_input('a + 1')
    assert stream.getvalue().endswith('42\n')


def test_an_exception_whose_message_runs_over_lines_is_named_by_its_first(session):
    """libtorch's c10::Error puts a backtrace of thirty lines in what():
    the prompt shows the first, and repl::thrown() keeps the whole text."""
    s, stream = session
    assert s.run_input('throw std::runtime_error("first\\nsecond\\nthird");')
    assert stream.getvalue().endswith(
        '[uncaught exception: std::runtime_error: first (2 more lines in repl::thrown())]\n')
    assert s.run_input('repl::thrown()')
    assert stream.getvalue().endswith('"first\\nsecond\\nthird"\n')
    assert s.run_input('throw std::runtime_error("one\\n");')   # a trailing newline is not a line
    assert stream.getvalue().endswith('[uncaught exception: std::runtime_error: one (0 more lines in repl::thrown())]\n')


def test_an_exception_from_an_initialiser_is_named_before_the_rebuild(session):
    """A declaration runs at file scope, outside any statement's handler, so
    its exception ends clang-repl: the terminate handler names it as a
    statement's is named, in place of libstdc++'s "terminate called"."""
    s, stream = session
    assert s.run_input('int a = 41;')
    assert s.run_input('auto bad = std::stoi("abc");')
    text = stream.getvalue()
    assert '[uncaught exception: std::invalid_argument: stoi]\n' in text and 'terminate called' not in text
    assert text.endswith('[clang-repl crashed (SIGABRT): restored 1 input]\n')
    assert s.run_input('a + 1')
    assert stream.getvalue().endswith('42\n')


def test_a_char_array_prints_up_to_its_last_character(session):
    """A buffer a C API filled (cudaDeviceProp::name, char[256]) prints its
    string, not the nulls after it; a null inside still shows."""
    s, stream = session
    assert s.run_input('char name[16] = "RTX 3090";')
    assert s.run_input('name')
    assert stream.getvalue().endswith('"RTX 3090"\n')
    assert s.run_input('char mid[6] = {\'a\', 0, \'b\'};')
    assert s.run_input('mid')
    assert stream.getvalue().endswith('"a\\0b"\n')
    assert s.run_input('wchar_t wide[8] = L"wide";')
    assert s.run_input('wide')
    assert stream.getvalue().endswith('L"wide"\n')


def test_names_can_be_declared_again(session):
    """A variable, a struct and a function declared again replace the old
    ones; a name a later input depends on stays, with the error."""
    s, stream = session
    assert s.run_input('int x = 1;')
    assert s.run_input('double x = 2.5;')
    assert s.run_input('x')
    assert stream.getvalue() == '[x redefined: 0 inputs replayed]\n2.5\n'
    assert s.run_input('struct S { int a; };')
    assert s.run_input('struct S { int a, b; };')
    assert s.run_input('S{1, 2}.b')
    assert stream.getvalue().endswith('[S redefined: 2 inputs replayed]\n2\n')   # `double x` and the printed `x`
    assert s.run_input('int f() { return 1; }') and s.run_input('int f() { return 2; }') and s.run_input('f()')
    assert stream.getvalue().endswith('[f redefined: 4 inputs replayed]\n2\n')
    assert s.run_input('int n = 1;') and s.run_input('int m = n + 1;') and s.run_input('int *p = &n;')
    assert s.run_input('double n = 1.5;')   # `int m = n + 1;` takes a double; `int *p = &n;` cannot
    out = stream.getvalue()
    assert '[n stays as it is: int *p = &n; needs the one there was]' in out and "error: redefinition of 'n'" in out
    assert [e.text for e in s.journal][-3:] == ['int n = 1;', 'int m = n + 1;', 'int *p = &n;']
    assert s.run_input('*p + m')
    assert stream.getvalue().endswith('3\n')


def test_a_link_failure_is_undone(session):
    s, stream = session
    assert s.run_input('int defined_one() { return 1; }')
    assert s.run_input('int declared_only();')
    s.run_input('declared_only();')
    assert 'that input failed to link' in stream.getvalue()
    assert s.run_input('defined_one() + 1')
    assert stream.getvalue().endswith('2\n')


def test_an_input_kept_from_linking_by_an_earlier_error_shows_its_second_run(session):
    s, stream = session
    assert s.run_input('std::istringstream in("abc");')
    s.run_input('std::string a{std::istreambuff_iterator<char>(in), {}};')   # did you mean istreambuf_iterator?
    # clang-repl 23 kept the iterator's templates that the typo instantiated, without their code: b
    # fails to link once, and cpp-repl runs it again in a fresh clang-repl.
    assert s.run_input('std::string b{std::istreambuf_iterator<char>(in), {}};')
    assert s.run_input('b')
    out = stream.getvalue()
    assert 'Symbols not found' not in out and out.endswith('"abc"\n'), out


def test_save_cpp_builds_and_prints_the_same(session, tmp_path):
    clangxx = sibling_clangxx()
    if not clangxx:
        pytest.skip('no clang++ next to clang-repl')
    s, stream = session
    inputs = ['#include <numeric>', 'std::vector<int> v{1, 2, 3, 4};',
              'int total(const std::vector<int> &x) { return std::accumulate(x.begin(), x.end(), 0); }',
              'total(v)', 'for (int x : v) {\n  std::cout << x << ";";\n}\nstd::cout << "\\n";',
              'std::map<int, char>{{1, \'a\'}}',
              # Variables a later function or lambda uses, one through another's initialiser.
              'int base = 1;', 'int n = base + 2;', 'int f() { return n; }', 'f()',
              'auto plus_n = [](int a) { return a + n; };', 'plus_n(1)',
              'int alive = 0;', 'struct Tracked { Tracked() { ++alive; } ~Tracked() { --alive; } };',
              'Tracked{}, alive',
              # A captured name stays a local of main() in the program, as typed.
              'int cap = 1;', 'auto plus_cap = [cap](int a) { return cap + a; };', 'plus_cap(1)']
    for text in inputs:
        assert s.run_input(text), stream.getvalue()
    # cpp-repl's own notes (the capture of cap) are not the program's output.
    in_repl = ''.join(line for line in stream.getvalue().splitlines(keepends=True)
                      if not (line.startswith('[') and line.rstrip().endswith(']')))
    source = tmp_path / 'saved.cpp'
    s.run_input(f'%save-cpp {source}')
    cflags = shlex.split(run_cpp_repl(['--cflags', '--no-config'], tmp_path).stdout)
    exe = tmp_path / 'saved'
    build = subprocess.run([clangxx, *cflags, str(source), '-o', str(exe)], capture_output=True, text=True)
    assert build.returncode == 0, build.stderr
    assert subprocess.run([str(exe)], capture_output=True, text=True).stdout == in_repl


def test_a_usd_session_saved_as_cpp_links(tmp_path):
    """--libs names the OpenUSD libraries a saved program calls into directly:
    SdfPath::GetName lives in sdf, which usd only pulls in at run time."""
    try:
        Config(Options(profiles=['usd'], no_config=True), backend=False)
    except ConfigError as e:
        pytest.skip(str(e))
    clangxx = sibling_clangxx()
    if not clangxx:
        pytest.skip('no clang++ next to clang-repl')
    (tmp_path / 'usd.repl').write_text('auto stage = UsdStage::CreateInMemory();\n'
                                       'auto xf = UsdGeomXform::Define(stage, SdfPath("/World"));\n'
                                       'xf.GetPrim().GetPath().GetName()\n'
                                       '%save-cpp saved.cpp\n')
    usd = ['-p', 'usd', '--no-config']
    repl = run_cpp_repl([*usd, '--batch', '--no-color', 'usd.repl'], tmp_path)
    if 'clang-repl failed to start' in repl.stderr:
        pytest.skip('the usd profile does not start with this clang-repl')
    assert repl.returncode == 0, repl.stdout + repl.stderr
    cflags = shlex.split(run_cpp_repl([*usd, '--cflags'], tmp_path).stdout)
    libs = shlex.split(run_cpp_repl([*usd, '--libs'], tmp_path).stdout)
    build = subprocess.run([clangxx, *cflags, 'saved.cpp', *libs, '-o', 'saved'], cwd=tmp_path,
                           capture_output=True, text=True)
    assert build.returncode == 0, build.stderr
    assert subprocess.run([str(tmp_path / 'saved')], capture_output=True, text=True).stdout == '"World"\n'


def test_a_program_runs_and_keeps_its_variables(tmp_path):
    (tmp_path / 'helper.h').write_text('inline int helper() { return 20; }\n')
    (tmp_path / 'prog.cpp').write_text('''\
#include <cstdio>
#include "helper.h"
#ifdef CPP_REPL
static const char *where = "repl";
#else
static const char *where = "native";
#endif
static int finish(int n)
{
  std::printf("finish %d %s\\n", n, where);
  return 0;
}
int main(int argc, char **argv)
{
  int n = helper() + argc;
  #pragma GCC unroll 2
  for (int i = 0; i < 2; ++i)
    std::printf("i=%d\\n", i);
  return finish(n);
}
''')
    result = run_cpp_repl(['--batch', '--no-color', 'prog.cpp'], tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'i=0\ni=1\n' in result.stdout
    assert 'finish 21 repl\n' in result.stdout


def test_a_function_defined_below_main_exists_when_main_runs(tmp_path):
    """The usual layout, a prototype above main() and the definition below
    it, links: main's statements run after everything else in the file."""
    (tmp_path / 'prog.cpp').write_text('''\
#include <iostream>
int helper(int);
int main()
{
  std::cout << helper(1) << '\\n';
  return 0;
}
int helper(int x) { return x * 2; }
''')
    result = run_cpp_repl(['--no-config', '--batch', '-q', 'prog.cpp'], tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout == '2\n'


def test_main_s_locals_are_used_by_lambdas_without_a_capture(tmp_path):
    """main()'s variables are globals in the session, which a lambda can
    neither capture by name nor through a default: the capture goes, with a
    note, and the lambda uses the global itself."""
    (tmp_path / 'prog.cpp').write_text('''\
#include <iostream>
int main() {
    int base = 10;
    auto add = [base](int x) { return base + x; };
    auto add2 = [&base](int x) { return base + x; };
    auto add3 = [=](int x) { return base + x; };
    std::cout << add(1) << " " << add2(2) << " " << add3(3) << "\\n";
    return 0;
}
''')
    result = run_cpp_repl(['--no-config', '--batch', '-q', 'prog.cpp'], tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout == ('[base is a global here: the lambda uses it without a capture]\n' * 2
                             + '[a lambda at file scope has no capture-default: it uses the globals it names]\n'
                             + '11 12 13\n')


def test_a_return_inside_main_s_control_flow(tmp_path):
    """`if (...) { ...; return 2; }` in main() ends the program as it does
    compiled: nothing after it runs, and cpp-repl exits with 2. No warning
    about the function cpp-repl runs the statement in."""
    (tmp_path / 'prog.cpp').write_text('''\
#include <cstdio>
int main()
{
  int n = 2;
  if (n == 0) {
    std::puts("none");
    return 1;
  }
  if (n == 2) {
    std::puts("two");
    return 2;
  }
  std::printf("n=%d\\n", n);
  return 0;
}
''')
    result = run_cpp_repl(['--batch', '--no-color', 'prog.cpp'], tmp_path)
    assert result.returncode == 2, result.stdout + result.stderr
    assert '\ntwo\n[main returned 2]\n' in result.stdout
    assert '\nn=2\n' not in result.stdout and '\nnone\n' not in result.stdout
    assert 'warning' not in result.stdout + result.stderr


def test_a_warning_inside_a_block_is_not_silenced(tmp_path):
    """Nothing about the function cpp-repl runs a block in turns a diagnostic
    off: a lambda that falls off its end warns inside an if as it does at
    top level."""
    (tmp_path / 'p.repl').write_text('if (true) { auto bad = []() -> int { }; }\nauto bad2 = []() -> int { };\n')
    result = run_cpp_repl(['--no-config', '--batch', '--no-color', 'p.repl'], tmp_path)
    assert result.stdout.count('warning: non-void lambda does not return a value [-Wreturn-type]') == 2, \
        result.stdout + result.stderr


def test_a_warning_on_a_bare_expression_shows_the_user_s_line_only(tmp_path):
    """The warning stays (the comma is the user's); its source line used to
    run on into the function the expression is printed from."""
    (tmp_path / 'p.repl').write_text('int left = 1, right = 2;\nleft, right\n')
    result = run_cpp_repl(['--no-config', '--batch', '--no-color', 'p.repl'], tmp_path)
    out = result.stdout
    assert 'warning: left operand of comma operator has no effect [-Wunused-value]' in out, out
    assert '\n    2 | left, right\n' in out and 'repl::' not in out and out.endswith('2\n')


def test_an_error_names_its_line_in_the_file(tmp_path):
    """Each input reaches clang at its own line and column: errors, __FILE__
    and __LINE__ name the file. Brief diagnostics, the default with --batch,
    keep to the code's own lines."""
    (tmp_path / 'p.cpp').write_text('''\
#include <cstdio>
#include <vector>
int main()
{
  std::vector<int> v{3, 1, 2};
  for (int x : v) {
    int y = "s";
  }
  std::sort(v.begin(), v.end(), [](int a) { return a; });
  std::printf("%s:%d\\n", __FILE__, __LINE__);
}
''')
    result = run_cpp_repl(['--no-config', '--batch', '--no-color', 'p.cpp'], tmp_path)
    out = result.stdout
    assert result.returncode == 1, out + result.stderr
    assert "p.cpp:7:9: error: cannot initialize a variable of type 'int'" in out
    assert '\n    7 |     int y = "s";\n' in out
    assert 'p.cpp:9:33: note: candidate function not viable' in out
    assert out.endswith('p.cpp:10\n')
    assert 'In file included from' not in out and 'cpp_repl_' not in out and 'input_line' not in out
    assert len(out.splitlines()) < 40
    full = run_cpp_repl(['--no-config', '--batch', '--no-color', '--diagnostics', 'full', 'p.cpp'], tmp_path)
    assert len(full.stdout.splitlines()) > 2 * len(out.splitlines())


@pytest.mark.parametrize('end, status', [('std::abort();', 134), ('std::exit(5);', 5),
                                         ('*(volatile int *)nullptr = 1;', 139), ('return 7;', 7),
                                         ('throw std::runtime_error("boom");', 134)])
def test_the_exit_status_is_the_program_s(tmp_path, end, status):
    """A program that returns from main, throws, crashes or calls exit()
    ends cpp-repl --batch with the status a shell would report for it."""
    (tmp_path / 'p.repl').write_text(f'std::puts("before");\n{end}\nstd::puts("after");\n')
    result = run_cpp_repl(['--no-config', '--batch', '--no-color', 'p.repl'], tmp_path)
    assert result.returncode == status, result.stdout + result.stderr
    assert 'before' in result.stdout and 'after' not in result.stdout


def test_what_the_program_prints_is_never_a_diagnostic(tmp_path):
    """Output that reads like clang's is the program's: the input is ok and
    journaled, and a "JIT session error" line restores nothing."""
    script = tmp_path / 'f.repl'
    script.write_text('std::cout << "fatal error: not really\\n";\nstd::cout << "JIT session error: not really\\n";\n'
                      'int kept = 5;\nkept\n')
    result = run_cpp_repl(['--no-config', '--batch', '--json', str(script)], tmp_path)
    records = [json.loads(line) for line in result.stdout.splitlines()]
    assert [r['status'] for r in records if 'input' in r] == ['ok'] * 4, result.stdout
    assert records[1]['output'] == 'JIT session error: not really\n' and 'notes' not in records[1]
    assert records[-1] == {'exit': 0, 'inputs': 4, 'failures': 0, 'skipped': 0}


@pytest.mark.parametrize('flag, any_text', [('-fno-exceptions', 'any(int)'), ('-fno-rtti', 'any(a value)')])
def test_a_project_without_exceptions_or_rtti(tmp_path, flag, any_text):
    """Both flags are common in projects, and compile_commands.json keeps
    them: the prelude and the function a statement runs in compile without
    exceptions and without RTTI."""
    script = tmp_path / 'f.repl'
    script.write_text('int y = 1;\nfor (int i = 0; i < 2; ++i) std::cout << i + y;\ny + 1\nstd::any(5)\n')
    result = run_cpp_repl([flag, '--no-config', '--batch', '-q', str(script)], tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout == f'12\n2\n{any_text}\n'   # the loop's line is ended for it
    if flag == '-fno-rtti':   # an uncaught exception is still named, by what RTTI leaves
        script.write_text('std::stoi("abc")\n')
        result = run_cpp_repl([flag, '--no-config', '--batch', '-q', str(script)], tmp_path)
        assert result.returncode == 134 and '[uncaught exception: std::exception: stoi]' in result.stdout


def test_an_endless_loop_stops_at_the_timeout(tmp_path):
    (tmp_path / 'p.repl').write_text('int n = 0;\nwhile (true) { ++n; }\nstd::puts("after");\n')
    result = run_cpp_repl(['--no-config', '--batch', '--no-color', '--timeout', '3', 'p.repl'], tmp_path)
    assert result.returncode == 124, result.stdout + result.stderr
    assert '[that input ran past 3 s: restored 1 input]' in result.stdout
    assert result.stdout.endswith('after\n')


def test_a_program_reads_cpp_repl_s_stdin(tmp_path):
    """cpp-repl --batch prog.cpp < input: the code reads the input, through
    std::cin and C's stdin, as the compiled program would."""
    (tmp_path / 'p.cpp').write_text('''\
#include <cstdio>
#include <iostream>
#include <string>
int main()
{
  int n = 0;
  std::cin >> n;
  std::string word;
  std::cin >> word;
  int m = 0;
  std::scanf("%d", &m);
  std::printf("%d %s %d\\n", n, word.c_str(), m);
}
''')
    result = run_cpp_repl(['--no-config', '--batch', '--no-color', 'p.cpp'], tmp_path, stdin='41 hello 7\n')
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.endswith('41 hello 7\n')


def libcxx_available():
    """Whether clang++ beside clang-repl can compile against libc++."""
    clangxx = sibling_clangxx()
    if not clangxx:
        return False
    probe = subprocess.run([clangxx, '-stdlib=libc++', '-std=c++23', '-fsyntax-only', '-x', 'c++', '-'],
                           input='#include <print>\nint main() { std::println("{}", 1); }\n',
                           capture_output=True, text=True)
    return probe.returncode == 0


def test_libcxx_has_the_cxx23_library(tmp_path):
    """-stdlib=libc++: std::println and std::expected from libc++, and the
    program's stdin still read in step by std::cin and scanf (take_stdin
    does without libstdc++'s own buffer)."""
    if not libcxx_available():
        pytest.skip('no libc++ for this clang')
    (tmp_path / 'p.repl').write_text('std::println("hello {}", 1)\n'
                                     'std::expected<int, std::string> e = 5;\ne\n'
                                     'int n = 0; std::cin >> n;\nint m = 0; std::scanf("%d", &m);\nn * 10 + m\n')
    result = run_cpp_repl(['--no-config', '-stdlib=libc++', '-std=c++23', '--batch', '-q', 'p.repl'], tmp_path,
                          stdin='4 2\n')
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout == 'hello 1\n5\n42\n'


def test_piped_inputs_leave_the_code_end_of_file(tmp_path):
    result = run_cpp_repl(['--no-config', '--no-color'], tmp_path, timeout=120,
                          stdin='int k = 5;\nstd::cin >> k;\nstd::cin.eof()\n')
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.endswith('true\n')


def test_quiet_and_json(tmp_path):
    (tmp_path / 'p.cpp').write_text('#include <cstdio>\nint main()\n{\n  std::puts("hi");\n  int x = "s";\n}\n')
    quiet = run_cpp_repl(['--no-config', '--batch', '--no-color', '-q', 'p.cpp'], tmp_path)
    assert quiet.returncode == 1
    assert quiet.stdout.startswith('hi\np.cpp:5:7: error: ') and 'c++>' not in quiet.stdout
    result = run_cpp_repl(['--no-config', '--batch', '--json', 'p.cpp'], tmp_path)
    records = [json.loads(line) for line in result.stdout.splitlines()]
    assert [(r.get('line'), r.get('status')) for r in records[:-1]] == [(1, 'ok'), (4, 'ok'), (5, 'error')]
    assert records[1]['output'] == 'hi\n' and records[-1] == {'exit': 1, 'inputs': 3, 'failures': 1, 'skipped': 0}


def test_timeit_times_statements_and_expressions(tmp_path):
    """%timeit of a void expression (a call for its effect) works like one
    with a value, and like a statement."""
    (tmp_path / 'p.repl').write_text('std::vector<int> u{3, 1, 2};\n%timeit std::sort(u.begin(), u.end())\n'
                                     '%timeit u.size()\n%timeit std::sort(u.begin(), u.end());\n')
    result = run_cpp_repl(['--no-config', '--batch', '-q', 'p.repl'], tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.count('per loop') == 3 and 'error' not in result.stdout


def test_time_tells_the_run_from_the_compile(tmp_path):
    """%time of a statement says how long the code itself ran, apart from
    compiling and linking it, and --json carries that as run_seconds. A
    declaration at file scope runs in no function, so it has neither."""
    (tmp_path / 'p.repl').write_text('int n = 0;\n%time for (int i = 0; i < 1000; ++i) n += i;\n%time int m = n;\n')
    result = run_cpp_repl(['--no-config', '--batch', '-q', 'p.repl'], tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    timed, plain = result.stdout.splitlines()
    assert timed.startswith('wall time: ') and ', of which the code ran ' in timed, result.stdout
    assert plain.startswith('wall time: ') and 'of which' not in plain, result.stdout
    (tmp_path / 'q.repl').write_text('int n = 0;\nfor (int i = 0; i < 1000; ++i) n += i;\nn\n')
    result = run_cpp_repl(['--no-config', '--batch', '--json', 'q.repl'], tmp_path)
    records = [json.loads(line) for line in result.stdout.splitlines()]
    assert 'run_seconds' not in records[0]
    assert 0 < records[1]['run_seconds'] < 0.1
    assert records[2]['output'] == '499500\n' and 0 < records[2]['run_seconds'] < 0.1
    # Two statements in one input run in two functions, and their runs add
    # up; %timeit times its statement itself and reports no run of its own.
    (tmp_path / 'r.repl').write_text('void nap() { std::this_thread::sleep_for(std::chrono::milliseconds(30)); }\n'
                                     'nap(); nap();\n%timeit 1 + 1\n')
    result = run_cpp_repl(['--no-config', '--batch', '--json', 'r.repl'], tmp_path)
    records = [json.loads(line) for line in result.stdout.splitlines()]
    assert records[1]['run_seconds'] >= 0.06, result.stdout
    assert records[2]['status'] == 'ok' and 'run_seconds' not in records[2], result.stdout


def test_import_std_is_explained(tmp_path):
    (tmp_path / 'p.repl').write_text('import std;\n')
    result = run_cpp_repl(['--no-config', '--batch', 'p.repl'], tmp_path)
    assert result.returncode == 1 and "[clang-repl has no module 'std': #include the headers]" in result.stdout


def test_a_library_named_with_l(tmp_path):
    """-L DIR -l NAME loads libNAME.so, and --libs links a saved program with it."""
    clangxx = sibling_clangxx()
    if not clangxx:
        pytest.skip('no clang++ next to clang-repl')
    (tmp_path / 'answer.cpp').write_text('int answer() { return 42; }\n')
    (tmp_path / 'lib').mkdir()
    build = subprocess.run([clangxx, '-shared', '-fPIC', 'answer.cpp', '-o', 'lib/libanswer.so'], cwd=tmp_path,
                           capture_output=True, text=True)
    assert build.returncode == 0, build.stderr
    (tmp_path / 'p.repl').write_text('int answer();\nanswer()\n')
    result = run_cpp_repl(['--no-config', '--batch', '-q', '-L', 'lib', '-lanswer', 'p.repl'], tmp_path)
    assert (result.returncode, result.stdout) == (0, '42\n'), result.stdout + result.stderr
    libs = run_cpp_repl(['--no-config', '-L', 'lib', '-l', 'answer', '--libs'], tmp_path).stdout
    assert str(tmp_path / 'lib' / 'libanswer.so') in libs


def test_a_session_that_stays_keeps_its_names(tmp_path):
    env = dict(os.environ, NO_COLOR='1', CPP_REPL_CLANG_REPL=CLANG_REPL)
    server = subprocess.Popen([sys.executable, str(CPP_REPL), '--no-config', '--serve', 'repl.sock'], cwd=tmp_path,
                              env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    def client(*args, stdin=''):
        return subprocess.run([sys.executable, str(CPP_REPL), '--connect', 'repl.sock', '-q', *args], cwd=tmp_path,
                              env=env, input=stdin, capture_output=True, text=True, timeout=300)

    try:
        for _ in range(600):
            if (tmp_path / 'repl.sock').exists():
                break
            time.sleep(0.1)
        assert client(stdin='int a = 41;\n').returncode == 0
        assert client(stdin='a + 1\n').stdout == '42\n'                  # the session goes on
        fresh = client('--fresh', stdin='a + 1\n')
        assert fresh.returncode == 1 and "undeclared identifier 'a'" in fresh.stdout
        client(stdin='%quit\n')
        assert server.wait(timeout=60) == 0
    finally:
        server.kill()
        server.wait()


def test_emit_and_flags(tmp_path):
    (tmp_path / 'p.cpp').write_text('int main() { int a = 1; return a; }\n')
    assert run_cpp_repl(['--emit', 'p.cpp'], tmp_path).stdout == 'int a = 1;\nreturn a;\n'
    cflags = run_cpp_repl(['--cflags', '-O2', '-DX=1'], tmp_path).stdout
    assert '-O2' in cflags and '-DX=1' in cflags and 'prelude' in cflags


def test_an_error_limit_cuts_an_input_short_and_the_run_goes_on(tmp_path):
    """-ferror-limit=1 stops clang at the first error of an input; the next
    input still runs."""
    (tmp_path / 'p.repl').write_text('int a = "s"; int b = "t"; int c = "u";\n'
                                     'std::puts("alive");\n')
    result = run_cpp_repl(['--no-config', '-ferror-limit=1', '--diagnostics', 'full', '--batch', '--no-color',
                           'p.repl'], tmp_path)
    assert result.returncode == 1, result.stdout + result.stderr
    assert result.stdout.count('error: cannot initialize') == 1
    assert 'too many errors emitted' in result.stdout
    assert result.stdout.endswith('alive\n')
    assert 'stuck' not in result.stdout


def test_a_prelude_that_fails_to_compile_stops_the_start(tmp_path):
    (tmp_path / 'bad.h').write_text('int broken = ;\n')
    (tmp_path / 'bad.toml').write_text('prelude = ["bad.h"]\n')
    (tmp_path / 'empty.repl').write_text('')
    result = run_cpp_repl(['--no-config', '-c', 'bad.toml', '--batch', 'empty.repl'], tmp_path)
    assert result.returncode == 2, result.stdout + result.stderr
    assert 'clang-repl failed to start' in result.stderr
    assert 'bad.h:1:' in result.stderr and 'error: expected expression' in result.stderr


def test_completion_reads_every_included_header(tmp_path):
    from cpp_repl.ui import completion_words, included_headers
    cfg = Config(Options(cwd=tmp_path, no_config=True, clang_repl=CLANG_REPL))
    if not sibling_clangxx():
        pytest.skip('no clang++ next to clang-repl')
    assert len(included_headers(cfg)) > 100
    words = completion_words(cfg)
    assert {'push_back', 'unordered_map', 'accumulate', 'make_shared', 'timeit'} <= words
