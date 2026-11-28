import pytest

from shell_lang.expand import UnboundVariableError, expand
from shell_lang.forms import FunctionRef, Simple, Special
from shell_lang.parser import ParseError


def test_user_function_shadows_core_keyword() -> None:
    script = expand("if() { echo x; }\nif a\n")
    command = script.statements[1].pipelines[0].commands[0]
    assert isinstance(command, Simple)
    assert isinstance(command.command, FunctionRef)


def test_core_keyword_builds_if_form() -> None:
    script = expand("if a; then echo y; fi\n")
    assert len(script.statements) == 1


def test_loop_variable_is_visible_in_body() -> None:
    expand("for x in a; do echo $x; done\n")


def test_unbound_lowercase_variable_raises() -> None:
    with pytest.raises(UnboundVariableError):
        expand("echo $nope\n")


def test_positional_parameter_is_special() -> None:
    script = expand("echo $1\n")
    command = script.statements[0].pipelines[0].commands[0]
    assert isinstance(command, Simple)
    assert isinstance(command.args[0], Special)
    assert command.args[0].name == "1"


@pytest.mark.parametrize("source", ["fi\n", "if x\n"])
def test_structure_errors_raise_parse_error(source: str) -> None:
    with pytest.raises(ParseError):
        expand(source)
