import pytest
from commands.spec.cat import Cat
from commands.spec.ls import Ls
from hypothesis import given
from hypothesis import strategies as st
from shell_lang import (
    AndOr,
    AndOrOp,
    DoubleQuoted,
    Duplicate,
    Escaped,
    InvalidArguments,
    InvalidSyntax,
    Literal,
    Pipeline,
    Program,
    Redirect,
    RedirectOp,
    SimpleCommand,
    SingleQuoted,
    Unsupported,
    Word,
    WordPart,
    parse,
    parse_word,
)


def merge[Part: WordPart](parts: list[Part]) -> list[Part | Literal]:
    merged: list[Part | Literal] = []

    for part in parts:
        last: Part | Literal | None = merged[-1] if len(merged) > 0 else None

        if isinstance(part, Literal) and isinstance(last, Literal):
            merged[-1] = Literal(text=last.text + part.text)
        else:
            merged.append(part)

    return merged


def unquoted(word: Word) -> str:
    texts: list[str] = []

    for part in word.parts:
        if isinstance(part, DoubleQuoted):
            texts.extend(inner.text for inner in part.parts)
        else:
            texts.append(part.text)

    return "".join(texts)


def command(
    named: tuple[str, type[Cat | Ls]],
    operands: list[Word],
    redirects: list[Redirect | Duplicate],
) -> SimpleCommand:
    name, kind = named

    return SimpleCommand(
        words=[Word([Literal(name)]), Word([Literal("--")]), *operands],
        command=kind.parse(["--", *(unquoted(operand) for operand in operands)]),
        redirects=redirects,
    )


NAMED: list[tuple[str, type[Cat | Ls]]] = [("cat", Cat), ("ls", Ls)]
LITERALS: st.SearchStrategy[Literal] = st.builds(
    Literal, st.text("abz019_-./*?:,+@%^~", min_size=1)
)
ESCAPES: st.SearchStrategy[Escaped] = st.builds(
    Escaped, st.sampled_from("a *\"'\\$`|;<>&#~=")
)
SINGLE_QUOTED: st.SearchStrategy[SingleQuoted] = st.builds(
    SingleQuoted, st.text('ab *"\\$`\n|;<>&#')
)
DOUBLE_QUOTED: st.SearchStrategy[DoubleQuoted] = st.builds(
    DoubleQuoted,
    st.lists(
        st.one_of(
            st.builds(Literal, st.text("ab *'\n|;<>&#", min_size=1)),
            st.builds(Escaped, st.sampled_from('$`"\\')),
        )
    ).map(merge),
)
WORDS: st.SearchStrategy[Word] = st.builds(
    Word,
    st.lists(
        st.one_of(LITERALS, ESCAPES, SINGLE_QUOTED, DOUBLE_QUOTED), min_size=1
    ).map(merge),
)
DESCRIPTORS: st.SearchStrategy[int] = st.integers(min_value=0, max_value=99)
REDIRECTS: st.SearchStrategy[Redirect | Duplicate] = st.one_of(
    st.builds(Redirect, st.none() | DESCRIPTORS, st.sampled_from([*RedirectOp]), WORDS),
    st.builds(Duplicate, DESCRIPTORS, DESCRIPTORS),
)
NAMES: frozenset[str] = frozenset(
    {"cat", "chmod", "cp", "grep", "ls", "mv", "rg", "stat"}
)
KNOWN: st.SearchStrategy[SimpleCommand] = st.builds(
    command,
    st.sampled_from(NAMED),
    st.lists(WORDS, max_size=3),
    st.lists(REDIRECTS, max_size=3),
)
UNKNOWN: st.SearchStrategy[SimpleCommand] = st.builds(
    SimpleCommand,
    st.lists(WORDS, min_size=1, max_size=4).filter(
        lambda words: unquoted(words[0]) not in NAMES
    ),
    st.none(),
    st.lists(REDIRECTS, max_size=3),
)
NAMELESS: st.SearchStrategy[SimpleCommand] = st.builds(
    SimpleCommand,
    st.just([]),
    st.none(),
    st.lists(REDIRECTS, min_size=1, max_size=3),
)
COMMANDS: st.SearchStrategy[SimpleCommand] = st.one_of(KNOWN, UNKNOWN, NAMELESS)
PIPELINES: st.SearchStrategy[Pipeline] = st.builds(
    Pipeline, st.lists(COMMANDS, min_size=1, max_size=3)
)
AND_ORS: st.SearchStrategy[AndOr] = st.builds(
    AndOr,
    PIPELINES,
    st.lists(st.tuples(st.sampled_from([*AndOrOp]), PIPELINES), max_size=3),
)
PROGRAMS: st.SearchStrategy[Program] = st.builds(Program, st.lists(AND_ORS, max_size=3))
UNSUPPORTED: st.SearchStrategy[str] = st.sampled_from(
    [
        "{} &",
        "! {}",
        "{} |& {}",
        "{} >|f",
        "{} <>f",
        "{} &>f",
        "{} <<<f",
        "{} <<E\nx\nE",
        "{} >&f",
        "{} >&-",
        "{} <&0",
        "X=1 {}",
        "({})",
        "{{ {}; }}",
        "if {}; then {}; fi",
        "{} $x",
        "{} ${{x}}",
        "{} $(x)",
        "{} `x`",
        '{} "$x"',
        "{} $((1))",
        "{} a\\\nb",
    ]
)
REFUSED: st.SearchStrategy[str] = st.sampled_from(
    ["cat --nope", "cat --number=3", "ls --nope", "cp", "mv", "chmod"]
)
INVALID: st.SearchStrategy[str] = st.sampled_from(
    ["{} |", "{} &&", "{} 'x", '{} "x', "{} >", "| {}", "{} ;; {}"]
)


def render_part(part: WordPart) -> str:
    match part:
        case Literal(text=text):
            return text
        case Escaped(text=text):
            return f"\\{text}"
        case SingleQuoted(text=text):
            return f"'{text}'"
        case DoubleQuoted(parts=parts):
            return '"' + "".join(render_part(inner) for inner in parts) + '"'


def render_word(word: Word) -> str:
    return "".join(render_part(part) for part in word.parts)


def render_redirect(redirect: Redirect | Duplicate) -> str:
    match redirect:
        case Redirect(descriptor=None, op=op, target=target):
            return f"{op}{render_word(target)}"
        case Redirect(descriptor=descriptor, op=op, target=target):
            return f"{descriptor}{op}{render_word(target)}"
        case Duplicate(descriptor=descriptor, target=target):
            return f"{descriptor}>&{target}"


def render_command(command: SimpleCommand) -> str:
    return " ".join(
        [
            *(render_word(word) for word in command.words),
            *(render_redirect(redirect) for redirect in command.redirects),
        ]
    )


def render_pipeline(pipeline: Pipeline) -> str:
    return " | ".join(render_command(command) for command in pipeline.commands)


def render_and_or(item: AndOr) -> str:
    return render_pipeline(item.first) + "".join(
        f" {op} {render_pipeline(pipeline)}" for op, pipeline in item.rest
    )


def render_program(program: Program) -> str:
    return " ; ".join(render_and_or(item) for item in program.items)


@given(WORDS)
def test_a_rendered_word_parses_to_itself(word: Word) -> None:
    source: str = render_word(word)

    assert parse_word(source, 0, len(source)) == word


@given(PROGRAMS)
def test_a_rendered_program_parses_to_itself(program: Program) -> None:
    assert parse(render_program(program)) == program


@given(PROGRAMS, st.sampled_from([" ; ", "\n", " ;\n", "\n\n# c\n"]))
def test_items_are_separated_by_semicolons_and_newlines(
    program: Program, separator: str
) -> None:
    source: str = separator.join(render_and_or(item) for item in program.items)

    assert parse(source) == program


@given(st.lists(st.sampled_from(["", "  ", "\t", "# c", "  # c ; d"])))
def test_a_source_with_no_command_is_an_empty_program(lines: list[str]) -> None:
    assert parse("\n".join(lines)) == Program(items=[])


@given(COMMANDS, DESCRIPTORS)
def test_duplicating_with_no_descriptor_duplicates_standard_output(
    command: SimpleCommand, target: int
) -> None:
    expected: SimpleCommand = SimpleCommand(
        words=command.words,
        command=command.command,
        redirects=[*command.redirects, Duplicate(descriptor=1, target=target)],
    )

    assert parse(f"{render_command(command)} >&{target}") == Program(
        items=[AndOr(first=Pipeline(commands=[expected]), rest=[])]
    )


@given(UNSUPPORTED, COMMANDS)
def test_a_construct_outside_the_language_is_unsupported(
    template: str, command: SimpleCommand
) -> None:
    rendered: str = render_command(command)

    with pytest.raises(Unsupported):
        parse(template.format(rendered, rendered))


@given(INVALID, COMMANDS)
def test_a_malformed_source_is_invalid_syntax(
    template: str, command: SimpleCommand
) -> None:
    rendered: str = render_command(command)

    with pytest.raises(InvalidSyntax):
        parse(template.format(rendered, rendered))


@given(st.one_of(UNKNOWN, NAMELESS))
def test_a_command_outside_the_specified_ones_keeps_only_its_words(
    command: SimpleCommand,
) -> None:
    assert parse(render_command(command)) == Program(
        items=[AndOr(first=Pipeline(commands=[command]), rest=[])]
    )


@given(REFUSED, COMMANDS)
def test_arguments_a_command_refuses_are_invalid(
    refused: str, command: SimpleCommand
) -> None:
    with pytest.raises(InvalidArguments):
        parse(f"{render_command(command)} && {refused}")
