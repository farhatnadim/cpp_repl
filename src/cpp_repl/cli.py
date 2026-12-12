"""The cpp-repl command."""

import argparse
import atexit
import importlib.util
import os
import shlex
import signal
import sys
from pathlib import Path

from . import __version__
from .config import DEFAULT_IMAGE, Config, ConfigError, Options, builtin_profiles
from .lexer import Origin
from .painter import Painter
from .session import OUT, JsonOutput, Output, Session, SessionError
from .sources import BlockReader, Input, inputs_from_file

DESCRIPTION = """\
A C++ REPL on top of clang-repl. It reads whole blocks, prints the value of a
bare expression, rebuilds the session after a crash or Ctrl-C, and turns
C++ sources into sessions and sessions back into C++ programs.

  cpp-repl                          an empty session
  cpp-repl -p eigen -O2 --native    Eigen loaded, optimised for this CPU
  cpp-repl prog.cpp                 run prog.cpp's main() and keep the prompt
  cpp-repl --batch prog.cpp         run it and exit (exit status: see below)
  cpp-repl --docker                 the same, in an image with the newest clang-repl
  cpp-repl --mcp                    serve the session to an MCP client, as the Claude Code plugin does
"""

EPILOG = """\
Compiler flags go to clang as they are: -I DIR, -isystem DIR, -iquote DIR,
-idirafter DIR, -D NAME[=VALUE], -U NAME, -O0 to -O3 (-Os, -Oz, -Ofast),
-std=..., -stdlib=libc++, -include FILE (a prelude of your own), -isysroot DIR,
--sysroot DIR, --gcc-toolchain=DIR, -nostdinc, -nostdinc++, -m..., -f...,
-W..., -w, -pedantic, -g, -pthread; -fsanitize is refused. A cpp-repl.toml in
the working directory or above adds its own (see docs/configuration.md).
Inside the REPL, %help lists the commands.

Exit status after running files: what the program ended with, when it did:
main()'s return value, exit(N)'s N, or 128 + the signal that killed it (139
for SIGSEGV, 134 for abort() and an uncaught exception); else 130 when Ctrl-C
stopped an input; else 124 when one ran past --timeout; else 1 when an input
failed to compile or link, a %save, %save-cpp or %load could not write or read
its file, or a %lib could not load its library; else 0. 2 when cpp-repl
cannot start, 1 after SIGTERM, 141 when the reader of its output went away.
"""

_WITH_VALUE = ('-I', '-isystem', '-iquote', '-idirafter', '-D', '-U', '-include', '-isysroot', '--sysroot')
_PREFIXES = ('-I', '-isystem', '-iquote', '-idirafter', '-D', '-U', '-O', '-std=', '-stdlib=', '-include',
             '-isysroot', '--sysroot=', '--gcc-toolchain=', '-nostdinc', '-m', '-f', '-W', '-g')


def split_compiler_flags(argv):
    """(compiler flags, the rest of argv). Compiler flags are the ones
    clang-repl gets; the rest are cpp-repl's own options and files."""
    flags, rest, i = [], [], 0
    while i < len(argv):
        a = argv[i]
        if a == '--':
            rest += argv[i:]
            break
        if a in _WITH_VALUE and i + 1 < len(argv):
            flags += argv[i:i + 2]
            i += 2
            continue
        if a.startswith(_PREFIXES) or a in ('-pthread', '-pedantic', '-w'):
            flags.append(a)
        else:
            rest.append(a)
        i += 1
    return flags, rest


def make_parser():
    parser = argparse.ArgumentParser(prog='cpp-repl', description=DESCRIPTION, epilog=EPILOG,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('files', nargs='*', type=Path,
                        help="C++ sources (main()'s body runs one statement at a time) "
                             'or saved .repl sessions to run first')
    parser.add_argument('-p', '--profile', action='append', default=[], metavar='NAME',
                        help=f'load a profile ({", ".join(builtin_profiles())}), or a cpp-repl.toml-style file by its '
                             'path; repeatable')
    parser.add_argument('-c', '--config', action='append', default=[], metavar='FILE',
                        help='read a cpp-repl.toml-style file; repeatable')
    parser.add_argument('--no-config', action='store_true',
                        help='ignore cpp-repl.toml in the working directory and above')
    parser.add_argument('--compile-commands', metavar='PATH',
                        help='take flags from compile_commands.json, or from a build directory holding one')
    parser.add_argument('--build-dir', metavar='DIR', help='the same as --compile-commands DIR')
    parser.add_argument('--lib', action='append', default=[], metavar='PATH',
                        help='load a shared library before the first input; repeatable')
    parser.add_argument('-l', dest='link_names', action='append', default=[], metavar='NAME',
                        help='load libNAME.so, found as the linker finds it: in the -L directories, '
                             "$LIBRARY_PATH, the usual places, then the loader's cache; repeatable")
    parser.add_argument('-L', dest='link_dirs', action='append', default=[], metavar='DIR',
                        help='a directory to look in for -l libraries; repeatable')
    parser.add_argument('--native', action='store_true',
                        help='compile for this CPU (-march=native), so that AVX and FMA are used')
    parser.add_argument('--no-std', action='store_true',
                        help='leave out the standard-library prelude, for a faster start')
    parser.add_argument('--no-pch', action='store_true',
                        help='start from the prelude headers, without the precompiled header cpp-repl builds '
                             'of them once per configuration')
    parser.add_argument('--clang-repl', metavar='PATH',
                        help='the clang-repl to run (default: $CPP_REPL_CLANG_REPL, then the newest '
                             'one on PATH or in /usr/lib/llvm-N/bin)')
    parser.add_argument('--batch', action='store_true',
                        help='run the files and exit (exit status: see below)')
    parser.add_argument('--stop-on-error', action='store_true',
                        help='stop running files at the first input that fails')
    parser.add_argument('--timeout', type=float, metavar='SECONDS',
                        help='stop an input that takes longer, compiling included, and go on without it')
    parser.add_argument('--emit', action='store_true',
                        help='print the inputs the files turn into, without running them')
    parser.add_argument('--cwd', type=Path, help='working directory of the session')
    parser.add_argument('--diagnostics', choices=('brief', 'full'),
                        help="how much of clang's diagnostics to show: brief (each input's first error, "
                             'source lines only from the code being run; the default with --batch or '
                             'input piped in) or full (the default at the prompt)')
    parser.add_argument('-q', '--quiet', action='store_true',
                        help='leave out the echo of each input run from a file or stdin')
    parser.add_argument('--json', action='store_true',
                        help='write a JSON object per input in place of the transcript: input, file, line, '
                             'status, seconds, run_seconds, output, notes and returned; between inputs {"output"} or '
                             '{"note"}; a last line holds exit, inputs, failures and skipped')
    parser.add_argument('--no-color', action='store_true', help='plain text (NO_COLOR=1 does the same)')
    parser.add_argument('--cflags', action='store_true',
                        help='print the compiler flags that build a %%save-cpp file, and exit')
    parser.add_argument('--libs', action='store_true',
                        help='print the linker flags for a %%save-cpp file, and exit')
    parser.add_argument('--version', action='version', version=f'cpp-repl {__version__}')
    stay = parser.add_argument_group('A session that stays, for a coding agent\'s loop')
    stay.add_argument('--serve', metavar='SOCKET',
                      help='keep this session running, and run what cpp-repl --connect SOCKET sends')
    stay.add_argument('--connect', metavar='SOCKET',
                      help='run the files, or stdin, in the session of cpp-repl --serve SOCKET')
    stay.add_argument('--fresh', action='store_true',
                      help='with --connect: run in an empty session, which the server keeps warm')
    stay.add_argument('--mcp', action='store_true',
                      help='serve this session to a Model Context Protocol client on stdin and stdout, with the '
                           'tools run_cpp, run_cpp_file, save_cpp and reset_session: what the Claude Code plugin '
                           'runs, and any MCP client can')
    docker = parser.add_argument_group('Docker')
    docker.add_argument('--docker', action='store_true',
                        help='run in a Docker image with the newest clang-repl')
    docker.add_argument('--image', help=f'the image (default: $CPP_REPL_IMAGE, then {DEFAULT_IMAGE})')
    docker.add_argument('--mount', action='append', default=[], metavar='DIR',
                        help='mount another directory, read-only; repeatable')
    docker.add_argument('--dry-run', action='store_true',
                        help='print the docker command instead of running it')
    return parser


def options_from(args, flags, colour, interactive=False):
    return Options(files=list(args.files), profiles=args.profile, configs=args.config,
                   no_config=args.no_config, compile_commands=args.compile_commands or args.build_dir,
                   flags=flags, libs=args.lib, native=args.native, no_std=args.no_std, no_pch=args.no_pch,
                   clang_repl=args.clang_repl, colour=colour, cwd=(args.cwd or Path.cwd()).resolve(),
                   diagnostics=args.diagnostics or ('full' if interactive else 'brief'),
                   stop_on_error=args.stop_on_error, timeout=args.timeout, quiet=args.quiet, json=args.json,
                   link_names=args.link_names, link_dirs=args.link_dirs)


def _fail(message):
    sys.stderr.write(f'cpp-repl: {message}\n')
    return 2


def _fileno(stream):
    try:
        return stream.fileno()
    except (AttributeError, OSError, ValueError):
        return None


def _stdin_line(more):
    line = sys.stdin.readline()
    if not line:
        raise EOFError
    return line.rstrip('\n')


def _mcp_session(options):
    """The session cpp-repl --mcp serves, made at the client's first call.
    stdout is the protocol's, so what cpp-repl says of the configuration
    goes to stderr, and the code reads end-of-file, not the client's
    messages. Raises ConfigError or SessionError."""
    cfg = Config(options)
    for note in cfg.notes:
        sys.stderr.write(f'[{note}]\n')
    session = Session(cfg, options.cwd, batch=False, out=Output(sys.stderr))
    atexit.register(session.close)
    return session


def main(argv=None):
    try:
        return _run(sys.argv[1:] if argv is None else list(argv))
    except BrokenPipeError:
        # Whoever read the output has gone (cpp-repl --batch f.cpp | head).
        # Python flushes stdout at exit: point it at /dev/null, so that the
        # flush stays quiet too.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 141   # 128 + SIGPIPE, what a shell reports for a C program


def _run(argv):
    flags, rest = split_compiler_flags(argv)
    args = make_parser().parse_args(rest)

    if args.mcp:
        if args.files:
            return _fail('--mcp runs no files: the client sends them, through its run_cpp_file tool')
        if args.serve or args.connect or args.batch or args.json or args.emit or args.cflags or args.libs:
            return _fail('--mcp serves the session on stdin and stdout: --serve, --connect, --batch, --json, '
                         '--emit, --cflags and --libs do not combine with it')
    if args.connect:
        from .server import connect
        if (flags or args.profile or args.config or args.compile_commands or args.build_dir or args.lib
                or args.link_names or args.link_dirs or args.native or args.no_std or args.no_pch or args.clang_repl
                or args.cwd):
            return _fail("--connect runs in the server's session, whose configuration is fixed: its flags, "
                         'profiles, libraries and directory are the server\'s. --timeout, --stop-on-error, '
                         '--diagnostics, -q, --json and --fresh apply to the run')
        return connect(args, _fail)

    # Without files, --batch would start clang-repl, run nothing and exit 0,
    # and --serve would never run them: both say so instead.
    if args.batch and not args.files and not (args.serve or args.emit or args.cflags or args.libs):
        return _fail('--batch runs files: name one, or leave out --batch to run inputs piped in')
    if args.serve and args.files:
        return _fail('--serve runs no files: start it without them, then send them with --connect')

    if args.docker:
        from .docker import run_in_docker
        try:
            return run_in_docker(argv, args, options_from(args, flags, colour=False))
        except ConfigError as e:
            return _fail(e)

    for f in args.files:
        if not f.is_file():
            return _fail(f'no such file: {f}')
    if args.emit:
        for f in args.files:
            for text in inputs_from_file(f):
                print(text)
        return 0

    interactive = not args.batch and not args.serve and not args.mcp and sys.stdin.isatty()
    # A server's output goes to its clients as text, unpainted.
    colour = (sys.stdout.isatty() and not args.no_color and not args.json and not args.serve and not args.mcp
              and not os.environ.get('NO_COLOR'))
    options = options_from(args, flags, colour, interactive)
    if args.mcp:
        if not options.cwd.is_dir():
            return _fail(f'no such directory: {options.cwd}')
        from .mcp import serve as serve_mcp
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
        signal.signal(signal.SIGHUP, lambda *_: sys.exit(1))
        return serve_mcp(lambda: _mcp_session(options))
    try:
        cfg = Config(options, backend=not (args.cflags or args.libs))
    except ConfigError as e:
        return _fail(e)
    if args.cflags or args.libs:
        out = (cfg.cflags() if args.cflags else []) + (cfg.link_flags() if args.libs else [])
        print(shlex.join(out))
        return 0
    cwd = options.cwd
    if not cwd.is_dir():
        return _fail(f'no such directory: {cwd}')
    painter = Painter.create(cfg.blocks, cfg.diagnostics) if colour else None

    if interactive:
        notes = ''.join(f'{note}\n' for note in cfg.notes + cfg.profile_notes)
        hint = ''
        if sys.stdout.isatty() and not importlib.util.find_spec('prompt_toolkit'):
            hint = 'For highlighting as you type: pip install prompt_toolkit\n'
        OUT.write(f'cpp-repl: {cfg.describe()}, in {cwd}\n{notes}{hint}'
                  '%help lists the commands; Ctrl-D quits. Starting clang-repl...\n')
    # The code reads cpp-repl's own stdin, as the compiled program would,
    # unless the inputs themselves come through it.
    piped = not interactive and not args.batch and not args.files
    out = JsonOutput() if args.json else OUT
    try:
        # A server's session recovers from a crash and keeps a spare, as
        # the prompt's does.
        session = Session(cfg, cwd, batch=not interactive and not args.serve, painter=painter, out=out,
                          program_input=None if piped else _fileno(sys.stdin))
    except KeyboardInterrupt:
        OUT.write('\n')
        return 130
    except SessionError as e:
        return _fail(e)
    atexit.register(session.close)
    if not interactive:
        # The prompt's first line says these. A batch run's stdout is the
        # program's own, so they go to stderr there, or into --json's notes,
        # which also name the project file read, since it runs code.
        for note in cfg.notes:
            if args.json:
                out.note(f'[{note}]')
            else:
                sys.stderr.write(f'[{note}]\n')
        if args.json and cfg.project_file:
            out.note(f'[configuration: {cfg.project_file}]')
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
    signal.signal(signal.SIGHUP, lambda *_: sys.exit(1))
    if args.serve:
        from .server import serve
        return serve(session, args.serve)

    status = None
    try:
        for i, f in enumerate(args.files):
            if not session.run_inputs(inputs_from_file(f, skip=session.prelude_names), echo=True):
                session.files_left_unrun(args.files[i + 1:])
                break
        if interactive:
            from .ui import interact
            interact(session, colour=painter is not None)
        elif not args.batch and not args.files:
            # Input piped in: run it like a file.
            reader = BlockReader(_stdin_line)
            inputs = []
            while True:
                try:
                    inputs.append(Input(reader.read(), Origin('<stdin>', reader.line, 0, 0)))
                except EOFError:
                    break
            session.run_inputs(inputs, echo=True)
    except KeyboardInterrupt:
        OUT.write('\n')
        status = 130
    except SystemExit as e:   # %quit, or a signal
        status = e.code if isinstance(e.code, int) else int(e.code is not None)
    if status is None:
        status = 0 if interactive else session.exit_status()
    if args.json:
        out.finish(status, session)
    return status
