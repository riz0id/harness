import pytest
from lark import Lark, Token, Tree

from shell_lang.grammar import GRAMMAR
from shell_lang.parser import ParseError, parse

AMBIGUITY_CHECKER: Lark = Lark(
    GRAMMAR,
    parser="earley",
    lexer="dynamic",
    propagate_positions=True,
    ambiguity="explicit",
)

TOKEN_KEEPER: Lark = Lark(
    GRAMMAR,
    parser="earley",
    lexer="dynamic",
    propagate_positions=True,
    keep_all_tokens=True,
)

ACCEPTED: list[tuple[str, set[str]]] = [
    ("", set()),
    ("ls\n", {"simple_command", "command_word"}),
    ("ls", {"simple_command"}),
    ("ls -l /tmp\n", {"simple_command", "command_word", "argument", "word"}),
    ("x=1\n", {"assignment_list", "variable_assignment"}),
    ("A=1 ls\n", {"simple_command", "assignment_list"}),
    ("ls &> out\n", {"redirection", "simple_command"}),
    ("ls 2>&1\n", {"redirection", "simple_command"}),
    ("ls >/dev/null\n", {"redirection", "simple_command"}),
    ("ls | wc -l\n", {"pipeline", "command"}),
    ("ls && wc\n", {"statement", "pipeline"}),
    ("sleep 1 &\n", {"statement"}),
    ("ls # comment\n", {"simple_command"}),
    ("(ls)\n", {"grouping", "block"}),
    ("f() { ls; }\n", {"function_head", "function_name"}),
    ("for x in a b; do ls; done\n", {"simple_command", "command_word"}),
    ('echo "$HOME"\n', {"double_quoted", "variable_expansion", "variable_name"}),
    ("echo $x-y\n", {"variable_expansion", "variable_name"}),
    ("echo 'a b'\n", {"single_quoted"}),
    ("echo $(ls)\n", {"command_substitution", "block"}),
    ("echo ${HOME:-x}\n", {"param_expansion", "param_word"}),
    ("echo $((1+2))\n", {"arith_expansion"}),
    ("[[ a == b ]]\n", {"test_form", "test_item"}),
    ("cat <<EOF\nhi\nEOF\n", {"redirection"}),
    ("case x in a) ls;; esac\n", {"simple_command", "command_word"}),
    ("if [ -f x ]; then echo y; fi\n", {"simple_command"}),
    ("ls \\\n  -l\n", {"simple_command", "argument"}),
    ("echo \\;\n", {"piece"}),
]

ACCEPTED_SOURCES: list[str] = [source for source, rules in ACCEPTED]

REJECTED: list[str] = [
    'echo "unterminated\n',
    "echo 'unterminated\n",
    "(ls\n",
    "echo $(ls\n",
    "> out\n",
    "ls 2>&1x\n",
]


def rule_names(tree: Tree[Token]) -> set[str]:
    return {str(subtree.data) for subtree in tree.iter_subtrees()}


@pytest.mark.parametrize(("source", "rules"), ACCEPTED)
def test_accepted_sources_produce_their_rules(source: str, rules: set[str]) -> None:
    tree: Tree[Token] = parse(source)
    assert rules <= rule_names(tree)


@pytest.mark.parametrize("source", REJECTED)
def test_rejected_sources_raise_parse_error(source: str) -> None:
    with pytest.raises(ParseError):
        parse(source)


END_OF_INPUT: int = -1


def test_end_of_input_error_reports_sentinel_position() -> None:
    source: str = "echo 'unterminated\n"
    with pytest.raises(ParseError) as error:
        parse(source)
    assert error.value.position == END_OF_INPUT


@pytest.mark.parametrize("source", ACCEPTED_SOURCES)
def test_accepted_sources_have_one_parse(source: str) -> None:
    tree: Tree[Token] = AMBIGUITY_CHECKER.parse(source)
    assert not any(subtree.data == "_ambig" for subtree in tree.iter_subtrees())


@pytest.mark.parametrize("source", ACCEPTED_SOURCES)
def test_tokens_reproduce_source(source: str) -> None:
    tree: Tree[Token] = TOKEN_KEEPER.parse(source)
    tokens: list[Token] = list(
        tree.scan_values(lambda value: isinstance(value, Token))
    )
    assert "".join(tokens) == source
