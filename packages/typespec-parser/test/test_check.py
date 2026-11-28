import pytest
from hypothesis import given
from hypothesis import strategies as st

from typespec_parser import ParseError, parse
from typespec_parser.lexer import KEYWORDS
from typespec_parser.nodes import File

KNOWN_DIRECTIVES: list[str] = ["deprecated", "suppress"]
IDENTIFIERS: st.SearchStrategy[str] = st.from_regex(
    r"[A-Za-z][A-Za-z0-9]{0,10}", fullmatch=True
).filter(lambda word: word not in KEYWORDS)
UNKNOWN_DIRECTIVES: st.SearchStrategy[str] = IDENTIFIERS.filter(
    lambda name: name not in KNOWN_DIRECTIVES
)
TEXT: st.SearchStrategy[str] = st.text(
    alphabet=st.characters(exclude_characters='"\\\r\n', exclude_categories=("Cs",))
)
DOTTED: st.SearchStrategy[list[str]] = st.lists(IDENTIFIERS, min_size=1, max_size=3)


def error_of(source: str, match: str) -> ParseError:
    excinfo: pytest.ExceptionInfo[ParseError]
    with pytest.raises(ParseError, match=match) as excinfo:
        parse(source)
    return excinfo.value


@given(IDENTIFIERS, TEXT, st.integers(min_value=0, max_value=3))
def test_import_after_using_is_rejected(name: str, path: str, lines: int) -> None:
    source: str = "\n" * lines + f'using {name};\nimport "{path}";'
    assert error_of(source, "import must precede").line == lines + 2


@given(IDENTIFIERS, TEXT)
def test_import_after_declaration_is_rejected(name: str, path: str) -> None:
    error: ParseError = error_of(
        f'model {name} {{}}\nimport "{path}";', "import must precede"
    )
    assert error.line == 2


@given(IDENTIFIERS, TEXT)
def test_import_inside_namespace_is_rejected(name: str, path: str) -> None:
    error_of(f'namespace {name} {{ import "{path}"; }}', "must be at the top level")


@given(IDENTIFIERS, TEXT)
def test_import_before_using_is_accepted(name: str, path: str) -> None:
    file: File = parse(f'import "{path}";\nusing {name};')
    assert len(file.items) == 2


@given(IDENTIFIERS, DOTTED)
def test_blockless_namespace_after_declaration_is_rejected(
    name: str, segments: list[str]
) -> None:
    source: str = f"model {name} {{}}\nnamespace {'.'.join(segments)};"
    assert error_of(source, "must precede declarations").line == 2


@given(IDENTIFIERS, IDENTIFIERS)
def test_second_blockless_namespace_is_rejected(first: str, second: str) -> None:
    error_of(f"namespace {first};\nnamespace {second};", "blockless namespace")


@given(IDENTIFIERS, IDENTIFIERS)
def test_nested_blockless_namespace_is_rejected(outer: str, inner: str) -> None:
    error_of(
        f"namespace {outer} {{ namespace {inner}; }}",
        "blockless namespace must be at the top level",
    )


@given(DOTTED, IDENTIFIERS)
def test_blockless_namespace_before_declarations_is_accepted(
    segments: list[str], name: str
) -> None:
    file: File = parse(f"namespace {'.'.join(segments)};\nmodel {name} {{}}")
    assert len(file.items) == 2


@given(IDENTIFIERS, TEXT)
def test_augment_target_must_be_a_reference(name: str, text: str) -> None:
    error_of(f'@@{name}("{text}");', "augment decorator target")


@given(IDENTIFIERS, IDENTIFIERS, TEXT)
def test_augment_reference_target_is_accepted(name: str, target: str, text: str) -> None:
    file: File = parse(f'@@{name}({target}, "{text}");')
    assert len(file.items) == 1


@given(IDENTIFIERS, IDENTIFIERS)
def test_required_template_parameter_after_default_is_rejected(
    required: str, defaulted: str
) -> None:
    error_of(f"model M<{defaulted} = string, {required}> {{}}", "without a default")


@given(IDENTIFIERS, IDENTIFIERS)
def test_defaults_after_required_parameters_are_accepted(
    required: str, defaulted: str
) -> None:
    file: File = parse(f"model M<{required}, {defaulted} = string> {{}}")
    assert len(file.items) == 1


@given(UNKNOWN_DIRECTIVES)
def test_unknown_directive_is_rejected(name: str) -> None:
    error_of(f"#{name}\nmodel M {{}}", "unknown directive")


@given(st.sampled_from(KNOWN_DIRECTIVES), TEXT)
def test_known_directives_are_accepted(name: str, text: str) -> None:
    file: File = parse(f'#{name} "{text}"\nmodel M {{}}')
    assert len(file.items) == 1


@given(UNKNOWN_DIRECTIVES)
def test_unknown_directive_on_member_is_rejected(name: str) -> None:
    error_of(f"model M {{ #{name}\n a: string; }}", "unknown directive")


@given(IDENTIFIERS, IDENTIFIERS)
def test_decorator_on_alias_is_rejected(name: str, target: str) -> None:
    error_of(f"@{name} alias A = {target};", "not allowed on aliases")


@given(IDENTIFIERS, IDENTIFIERS)
def test_decorator_on_spread_is_rejected(name: str, target: str) -> None:
    error_of(f"model M {{ @{name} ...{target}; }}", "not allowed on spreads")
