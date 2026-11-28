import pytest
from hypothesis import given
from hypothesis import strategies as st
from lark import Token

from typespec_parser.lexer import KEYWORDS, PUNCTUATION, LexError, Scanner

ENCODINGS: dict[str, str] = {
    "\r": "\\r",
    "\n": "\\n",
    "\t": "\\t",
    '"': '\\"',
    "\\": "\\\\",
    "$": "\\$",
    "@": "\\@",
    "`": "\\`",
}

ESCAPE_LETTERS: str = "abcdefghijklmopqsuvwxyz"
KEYWORD_NAMES: list[str] = sorted(KEYWORDS)
PUNCTUATION_PAIRS: list[tuple[str, str]] = [
    pair for pair in PUNCTUATION if pair[0] != "#"
]

IDENTIFIERS: st.SearchStrategy[str] = st.from_regex(
    r"[A-Za-z][A-Za-z0-9]{0,10}", fullmatch=True
).filter(lambda word: word not in KEYWORDS)
PLAIN_TEXT: st.SearchStrategy[str] = st.text(
    alphabet=st.characters(exclude_characters='"\\\r\n', exclude_categories=("Cs",))
)
ESCAPABLE_TEXT: st.SearchStrategy[str] = st.text(alphabet='\r\n\t"\\$@`abcxyz ')
BLOCK_TEXT: st.SearchStrategy[str] = st.text(
    alphabet=st.characters(exclude_categories=("Cs",))
).filter(lambda text: "*/" not in text and not text.startswith(("*", "/")))


def encode(text: str) -> str:
    return "".join(ENCODINGS.get(character, character) for character in text)


def scan(source: str) -> list[Token]:
    return list(Scanner(source).tokens())


def lex_error(source: str, match: str) -> LexError:
    excinfo: pytest.ExceptionInfo[LexError]
    with pytest.raises(LexError, match=match) as excinfo:
        scan(source)
    return excinfo.value


@given(st.sampled_from(KEYWORD_NAMES))
def test_keyword_lexes_to_its_own_token_type(keyword: str) -> None:
    tokens: list[Token] = scan(keyword)
    assert [token.type for token in tokens] == [keyword.upper()]
    assert [token.value for token in tokens] == [keyword]


@given(IDENTIFIERS)
def test_identifier_lexes_as_name(name: str) -> None:
    tokens: list[Token] = scan(name)
    assert [token.type for token in tokens] == ["NAME"]
    assert tokens[0].value == name


@given(st.one_of(IDENTIFIERS, st.sampled_from(KEYWORD_NAMES)))
def test_backticked_word_is_always_a_name(word: str) -> None:
    tokens: list[Token] = scan("`" + word + "`")
    assert [token.type for token in tokens] == ["NAME"]
    assert tokens[0].value == word


@given(ESCAPABLE_TEXT)
def test_string_escapes_decode_to_the_original_text(text: str) -> None:
    tokens: list[Token] = scan('"' + encode(text) + '"')
    assert [token.type for token in tokens] == ["STRING"]
    assert tokens[0].value == text


@given(ESCAPABLE_TEXT)
def test_backticked_name_escapes_decode_to_the_original_text(text: str) -> None:
    tokens: list[Token] = scan("`" + encode(text) + "`")
    assert [token.type for token in tokens] == ["NAME"]
    assert tokens[0].value == text


@given(st.sampled_from(ESCAPE_LETTERS))
def test_unknown_escape_is_rejected(letter: str) -> None:
    lex_error('"\\' + letter + '"', "invalid escape sequence")


@given(PLAIN_TEXT)
def test_unterminated_string_is_rejected(text: str) -> None:
    lex_error('"' + text, "unterminated string")


@given(
    st.text(alphabet=" \t", max_size=8),
    st.lists(PLAIN_TEXT, min_size=1, max_size=4),
)
def test_triple_quoted_string_removes_closing_indentation(
    indent: str, lines: list[str]
) -> None:
    body: str = "\n".join(indent + line for line in lines)
    tokens: list[Token] = scan('"""\n' + body + "\n" + indent + '"""')
    assert [token.type for token in tokens] == ["STRING"]
    assert tokens[0].value == "\n".join(lines)


@given(PLAIN_TEXT)
def test_triple_quoted_string_must_break_after_opening(text: str) -> None:
    lex_error('"""' + text + '"""', "must start with a line break")


@given(PLAIN_TEXT.filter(lambda text: text.strip(" \t\f") != ""))
def test_triple_quoted_string_must_close_on_its_own_line(text: str) -> None:
    lex_error('"""\n' + text + '"""', "must end on its own line")


@given(BLOCK_TEXT.filter(lambda text: text != ""))
def test_block_comment_produces_no_tokens(text: str) -> None:
    assert scan("/*" + text + "*/") == []


@given(BLOCK_TEXT)
def test_doc_comment_carries_its_text(text: str) -> None:
    tokens: list[Token] = scan("/**" + text + "*/")
    assert [token.type for token in tokens] == ["DOC"]
    assert tokens[0].value == text


@given(PLAIN_TEXT)
def test_line_comment_produces_no_tokens(text: str) -> None:
    assert scan("//" + text) == []


@given(st.text().filter(lambda text: "*/" not in text))
def test_unterminated_block_comment_is_rejected(text: str) -> None:
    lex_error("/*" + text, "unterminated comment")


@given(PLAIN_TEXT.filter(lambda text: "`" not in text))
def test_unterminated_backtick_name_is_rejected(text: str) -> None:
    lex_error("`" + text, "unterminated backtick identifier")


@given(
    PLAIN_TEXT.filter(lambda text: "`" not in text),
    PLAIN_TEXT.filter(lambda text: "`" not in text),
)
def test_backticked_name_rejects_raw_line_breaks(left: str, right: str) -> None:
    lex_error("`" + left + "\n" + right + "`", "unterminated backtick identifier")


@given(st.integers(min_value=0))
def test_decimal_integer_lexes_as_number(number: int) -> None:
    tokens: list[Token] = scan(str(number))
    assert [token.type for token in tokens] == ["NUMBER"]
    assert tokens[0].value == str(number)


@given(st.integers(min_value=0))
def test_hexadecimal_and_binary_integers_lex_as_numbers(number: int) -> None:
    for literal in (hex(number), bin(number)):
        tokens: list[Token] = scan(literal)
        assert [token.type for token in tokens] == ["NUMBER"]
        assert tokens[0].value == literal


@given(IDENTIFIERS, st.integers(min_value=0))
def test_minus_before_digit_is_part_of_the_number(name: str, number: int) -> None:
    tokens: list[Token] = scan(name + "-" + str(number))
    assert [token.type for token in tokens] == ["NAME", "NUMBER"]
    assert tokens[1].value == "-" + str(number)


@given(st.integers(min_value=0))
def test_minus_followed_by_space_is_rejected(number: int) -> None:
    lex_error("- " + str(number), "invalid character")


@given(IDENTIFIERS, PLAIN_TEXT)
def test_directive_line_ends_at_its_newline(name: str, argument: str) -> None:
    tokens: list[Token] = scan("#" + name + ' "' + argument + '"\nmodel')
    assert [token.type for token in tokens] == [
        "HASH",
        "NAME",
        "STRING",
        "NEWLINE",
        "MODEL",
    ]
    assert tokens[2].value == argument


@given(IDENTIFIERS)
def test_directive_at_end_of_input_emits_newline(name: str) -> None:
    tokens: list[Token] = scan("#" + name)
    assert [token.type for token in tokens] == ["HASH", "NAME", "NEWLINE"]


@given(IDENTIFIERS, IDENTIFIERS, st.sampled_from(["\n", "\r\n", "\r"]))
def test_newline_outside_a_directive_is_not_a_token(
    first: str, second: str, separator: str
) -> None:
    tokens: list[Token] = scan(first + separator + second)
    assert [token.type for token in tokens] == ["NAME", "NAME"]


@given(st.integers(min_value=0, max_value=5), st.integers(min_value=0, max_value=6))
def test_token_position_follows_line_breaks_and_indentation(
    lines: int, indent: int
) -> None:
    tokens: list[Token] = scan("\n" * lines + " " * indent + "model")
    assert tokens[0].line == lines + 1
    assert tokens[0].column == indent + 1


@given(st.sampled_from(PUNCTUATION_PAIRS))
def test_punctuation_lexes_to_its_token_type(pair: tuple[str, str]) -> None:
    literal: str = pair[0]
    token_type: str = pair[1]
    tokens: list[Token] = scan(literal)
    assert [token.type for token in tokens] == [token_type]
    assert tokens[0].value == literal


@given(st.sampled_from(["%", "^", "~", "!", "'", "*", "/", "\\", "$"]))
def test_characters_without_a_token_are_rejected(character: str) -> None:
    lex_error("model " + character, "invalid character")


@given(st.integers(min_value=0, max_value=5), st.sampled_from(["%", "^", "~", "!", "$"]))
def test_lex_error_reports_its_position(lines: int, character: str) -> None:
    error: LexError = lex_error("\n" * lines + "model " + character, "invalid character")
    assert error.line == lines + 1
    assert error.column == 7
