'''The check bin/cpp-repl makes before it imports cpp_repl.cli.'''

import pytest

from cpp_repl.pyversion import check_python


def test_older_python_ends_with_one_line_and_exit_2(capsys):
    with pytest.raises(SystemExit) as caught:
        check_python(version=(3, 10, 19))
    assert caught.value.code == 2
    message = capsys.readouterr().err
    assert message.count('\n') == 1
    assert 'Python 3.11' in message
    assert '3.10.19' in message
    assert 'bin/cpp-repl' in message


@pytest.mark.parametrize('version', [(3, 11, 0), (3, 12, 3), (3, 13, 0)])
def test_supported_python_passes(version):
    check_python(version=version)


def test_running_interpreter_passes():
    check_python()
