import pytest

from shell_lang.binder import (
    CommandRef,
    EnvRef,
    FunctionRef,
    UnboundVariableError,
    VariableRef,
    bind,
)
from shell_lang.parser import ParseError
from shell_lang.scopes import AmbiguousBindingError

RESOLUTIONS: list[tuple[str, list[tuple[str, str]]]] = [
    ("ls\n", [("CommandRef", "ls")]),
    ("x=1\n", [("VariableWrite", "x")]),
    (
        "x=1\necho $x\n",
        [("CommandRef", "echo"), ("VariableRead", "x"), ("VariableWrite", "x")],
    ),
    ("A=1\n", [("EnvWrite", "A")]),
    ("echo $HOME\n", [("CommandRef", "echo"), ("EnvRead", "HOME")]),
    ("f() { ls; }\nf\n", [("CommandRef", "ls"), ("FunctionRef", "f")]),
    ("f\nf() { ls; }\n", [("CommandRef", "ls"), ("FunctionRef", "f")]),
    (
        "f() { g() { ls; }; g; }\ng\n",
        [("CommandRef", "g"), ("CommandRef", "ls"), ("FunctionRef", "g")],
    ),
    (
        "x=1\n( x=2 )\necho $x\n",
        [
            ("CommandRef", "echo"),
            ("VariableRead", "x"),
            ("VariableWrite", "x"),
            ("VariableWrite", "x"),
        ],
    ),
    (
        "{ x=1; }\necho $x\n",
        [("CommandRef", "echo"), ("VariableRead", "x"), ("VariableWrite", "x")],
    ),
    (
        "x=1\nf() { echo $x; }\nf\n",
        [
            ("CommandRef", "echo"),
            ("FunctionRef", "f"),
            ("VariableRead", "x"),
            ("VariableWrite", "x"),
        ],
    ),
]


def describe(source: str) -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    for occurrence in bind(source):
        result: FunctionRef | CommandRef | VariableRef | EnvRef = occurrence.result
        if isinstance(result, FunctionRef):
            pairs.append(("FunctionRef", result.binding.name))
        elif isinstance(result, CommandRef):
            pairs.append(("CommandRef", result.name))
        elif isinstance(result, VariableRef):
            variable_label: str = "VariableWrite" if result.assigns else "VariableRead"
            pairs.append((variable_label, result.binding.name))
        else:
            env_label: str = "EnvWrite" if result.assigns else "EnvRead"
            pairs.append((env_label, result.name))
    return sorted(pairs)


@pytest.mark.parametrize(("source", "expected"), RESOLUTIONS)
def test_bind_resolves_references(
    source: str, expected: list[tuple[str, str]]
) -> None:
    assert describe(source) == sorted(expected)


def test_two_definitions_in_one_scope_are_ambiguous() -> None:
    with pytest.raises(AmbiguousBindingError):
        bind("f() { ls; }\nf() { ls; }\nf\n")


def test_unbound_variable_raises() -> None:
    with pytest.raises(UnboundVariableError):
        bind("echo $nope\n")


def test_variable_assigned_in_function_is_not_visible_outside() -> None:
    with pytest.raises(UnboundVariableError):
        bind("f() { y=1; }\necho $y\n")


def test_bind_rejects_invalid_source() -> None:
    with pytest.raises(ParseError):
        bind("echo 'unterminated\n")
