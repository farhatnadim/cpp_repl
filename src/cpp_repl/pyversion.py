'''The Python version check of bin/cpp-repl.

It lives in its own module because it has to run before anything that needs
3.11: config.py imports tomllib, which older Pythons do not have, so the
import itself is what ends with a traceback.
'''

import sys

MINIMUM = (3, 11)


def check_python(minimum=MINIMUM, version=None):
    '''End with one line and exit 2 when this Python is older than minimum.

    version is for the tests; without it the running interpreter is checked.
    '''
    info = sys.version_info if version is None else version
    info = tuple(info)
    if info[:2] < tuple(minimum):
        found = '.'.join(str(part) for part in info[:3])
        wanted = '.'.join(str(part) for part in minimum)
        print(
            f'cpp-repl needs Python {wanted} or newer, and the python3 on PATH is '
            f'{found}; put a newer python3 first on PATH, or run it with one: '
            f'python3.13 bin/cpp-repl',
            file=sys.stderr,
        )
        raise SystemExit(2)
