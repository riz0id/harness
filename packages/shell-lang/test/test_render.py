import pytest

from shell_lang.expand import expand
from shell_lang.render import render

CANONICAL: list[tuple[str, str]] = [
    ("", ""),
    ("ls\n", "ls"),
    ("ls -l /tmp\n", "ls -l /tmp"),
    ("ls  -l   /tmp\n", "ls -l /tmp"),
    ("ls ; wc\n", "ls; wc"),
    ("ls # comment\n", "ls"),
    ("x=1\n", "x=1"),
    ('A="a b"\n', 'A="a b"'),
    ("A=1 ls\n", "A=1 ls"),
    ("ls | wc -l\n", "ls | wc -l"),
    ("ls && wc\n", "ls && wc"),
    ("sleep 1 &\n", "sleep 1 &"),
    ("(ls)\n", "(ls)"),
    ("{ ls; }\n", "{ ls; }"),
    ("{ }\n", "{ }"),
    ("f() { ls; }\n", "f() { ls; }"),
    ('echo "$HOME"\n', 'echo "$HOME"'),
    ("echo 'a b'\n", "echo 'a b'"),
    ("echo $HOME-Y\n", "echo $HOME-Y"),
    ("ls &> out\n", "ls &> out"),
    ("ls 2>&1\n", "ls 2>&1"),
    ("ls >/dev/null\n", "ls > /dev/null"),
    ("echo \\;\n", "echo \\;"),
    ("echo $(ls)\n", "echo $(ls)"),
    ("echo ${HOME:-x}\n", "echo ${HOME:-x}"),
    ("echo $((1+2))\n", "echo $((1+2))"),
    ("[[ a == b ]]\n", "[[ a == b ]]"),
    ("cat <<EOF\nhi\nEOF\n", "cat <<EOF\nhi\nEOF"),
    ("for x in a b; do ls; done\n", "for x in a b; do ls; done"),
    ("for f in *.txt; do echo $f; done\n", "for f in *.txt; do echo $f; done"),
    ("while true; do echo y; done\n", "while true; do echo y; done"),
    ("if [ -f x ]; then echo y; fi\n", "if [ -f x ]; then echo y; fi"),
    ("case x in a) ls;; esac\n", "case x in a) ls;; esac"),
    ("ls \\\n  -l\n", "ls -l"),
]

SOURCES: list[str] = [source for source, expected in CANONICAL]


@pytest.mark.parametrize(("source", "expected"), CANONICAL)
def test_render_is_canonical(source: str, expected: str) -> None:
    assert render(expand(source)) == expected


@pytest.mark.parametrize("source", SOURCES)
def test_render_is_idempotent(source: str) -> None:
    once: str = render(expand(source))
    twice: str = render(expand(once))
    assert twice == once
