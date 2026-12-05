import pytest
from hypothesis import given
from hypothesis import strategies as st
from shell_lang import (
    AndOr,
    AndOrOp,
    Assignment,
    DoubleQuoted,
    Duplicate,
    Escaped,
    For,
    If,
    InvalidSyntax,
    Literal,
    Pipeline,
    Program,
    Redirect,
    RedirectOp,
    SimpleCommand,
    SingleQuoted,
    Stage,
    Unsupported,
    Variable,
    While,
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


def nonempty(command: SimpleCommand) -> bool:
    return (
        len(command.assignments) > 0
        or len(command.words) > 0
        or len(command.redirects) > 0
    )


def single_body(word: Word) -> list[AndOr]:
    command: SimpleCommand = SimpleCommand(assignments=[], words=[word], redirects=[])

    return [AndOr(first=Pipeline(commands=[command]), rest=[])]


RESERVED: frozenset[str] = frozenset(
    {"if", "then", "elif", "else", "fi", "while", "until", "for", "in", "do", "done"}
)
NAMES: st.SearchStrategy[str] = st.from_regex(
    r"[A-Za-z_][A-Za-z0-9_]{0,5}", fullmatch=True
).filter(lambda name: name not in RESERVED)
VARIABLES: st.SearchStrategy[Variable] = st.builds(Variable, NAMES | st.just("?"))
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
            VARIABLES,
        )
    ).map(merge),
)
WORDS: st.SearchStrategy[Word] = st.builds(
    Word,
    st.lists(
        st.one_of(LITERALS, ESCAPES, SINGLE_QUOTED, DOUBLE_QUOTED, VARIABLES),
        min_size=1,
    ).map(merge),
)
ASSIGNMENTS: st.SearchStrategy[Assignment] = st.builds(
    Assignment, NAMES, WORDS | st.just(Word(parts=[]))
)
DESCRIPTORS: st.SearchStrategy[int] = st.integers(min_value=0, max_value=2)
REDIRECTS: st.SearchStrategy[Redirect | Duplicate] = st.one_of(
    st.builds(Redirect, st.none() | DESCRIPTORS, st.sampled_from([*RedirectOp]), WORDS),
    st.builds(Duplicate, DESCRIPTORS, DESCRIPTORS),
)
COMMANDS: st.SearchStrategy[SimpleCommand] = st.builds(
    SimpleCommand,
    st.lists(ASSIGNMENTS, max_size=2),
    st.lists(WORDS, max_size=3),
    st.lists(REDIRECTS, max_size=3),
).filter(nonempty)
SIMPLE_PIPELINES: st.SearchStrategy[Pipeline] = st.builds(
    Pipeline, st.lists(COMMANDS, min_size=1, max_size=3)
)
SIMPLE_AND_ORS: st.SearchStrategy[AndOr] = st.builds(
    AndOr,
    SIMPLE_PIPELINES,
    st.lists(st.tuples(st.sampled_from([*AndOrOp]), SIMPLE_PIPELINES), max_size=2),
)
BODIES: st.SearchStrategy[list[AndOr]] = st.lists(
    SIMPLE_AND_ORS, min_size=1, max_size=2
)
SINGLE_BODIES: st.SearchStrategy[list[AndOr]] = WORDS.map(single_body)
COMPOUNDS: st.SearchStrategy[Stage] = st.one_of(
    st.builds(If, BODIES, BODIES, st.just([]) | BODIES),
    st.builds(While, BODIES, BODIES, st.booleans()),
    st.builds(For, NAMES, st.lists(WORDS, max_size=3), BODIES),
)
PIPELINES: st.SearchStrategy[Pipeline] = SIMPLE_PIPELINES | st.builds(
    Pipeline, st.lists(COMPOUNDS, min_size=1, max_size=1)
)
AND_ORS: st.SearchStrategy[AndOr] = st.builds(
    AndOr,
    PIPELINES,
    st.lists(st.tuples(st.sampled_from([*AndOrOp]), PIPELINES), max_size=2),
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
        "{} 3>f",
        "{} >&3",
        "({})",
        "{{ {}; }}",
        "{} | if {}; then {}; fi",
        "if {}; then {}; fi >f",
        "for x; do {}; done",
        "{} $1",
        "{} ${{x:-y}}",
        "{} $(x)",
        "{} `x`",
        "{} $((1))",
        "{} a\\\nb",
    ]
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
        case Variable(name=name):
            return f"${{{name}}}"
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
            *(
                f"{assignment.name}={render_word(assignment.value)}"
                for assignment in command.assignments
            ),
            *(render_word(word) for word in command.words),
            *(render_redirect(redirect) for redirect in command.redirects),
        ]
    )


def render_items(items: list[AndOr]) -> str:
    return " ; ".join(render_and_or(item) for item in items)


def render_stage(stage: Stage) -> str:
    match stage:
        case SimpleCommand():
            return render_command(stage)
        case If(condition=condition, then=then, otherwise=[]):
            return f"if {render_items(condition)}; then {render_items(then)}; fi"
        case If(condition=condition, then=then, otherwise=otherwise):
            return (
                f"if {render_items(condition)}; then {render_items(then)}; "
                f"else {render_items(otherwise)}; fi"
            )
        case While(condition=condition, body=body, until=until):
            keyword: str = "until" if until else "while"
            return f"{keyword} {render_items(condition)}; do {render_items(body)}; done"
        case For(name=name, items=items, body=body):
            words: str = "".join(f" {render_word(word)}" for word in items)
            return f"for {name} in{words}; do {render_items(body)}; done"


def render_pipeline(pipeline: Pipeline) -> str:
    return " | ".join(render_stage(stage) for stage in pipeline.commands)


def render_and_or(item: AndOr) -> str:
    return render_pipeline(item.first) + "".join(
        f" {op} {render_pipeline(pipeline)}" for op, pipeline in item.rest
    )


def render_program(program: Program) -> str:
    return render_items(program.items)


@given(WORDS)
def test_a_rendered_word_parses_to_itself(word: Word) -> None:
    source: str = render_word(word)

    assert parse_word(source, 0, len(source)) == word


@given(NAMES)
def test_a_bare_variable_parses_as_a_braced_one(name: str) -> None:
    source: str = f"${name}"

    assert parse_word(source, 0, len(source)) == Word(parts=[Variable(name=name)])


@given(LITERALS)
def test_a_dollar_that_starts_no_expansion_is_literal(literal: Literal) -> None:
    source: str = f"{literal.text}$"

    assert parse_word(source, 0, len(source)) == Word(parts=[Literal(text=source)])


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


@given(SINGLE_BODIES, SINGLE_BODIES, SINGLE_BODIES, SINGLE_BODIES)
def test_elif_is_an_if_in_the_else_branch(
    condition: list[AndOr],
    then: list[AndOr],
    other: list[AndOr],
    otherwise: list[AndOr],
) -> None:
    inner: If = If(condition=other, then=then, otherwise=otherwise)
    expected: If = If(
        condition=condition,
        then=then,
        otherwise=[AndOr(first=Pipeline(commands=[inner]), rest=[])],
    )
    source: str = (
        f"if {render_items(condition)}; then {render_items(then)}; "
        f"elif {render_items(other)}; then {render_items(then)}; "
        f"else {render_items(otherwise)}; fi"
    )

    assert parse(source) == Program(
        items=[AndOr(first=Pipeline(commands=[expected]), rest=[])]
    )


@given(COMMANDS, DESCRIPTORS)
def test_duplicating_with_no_descriptor_duplicates_standard_output(
    command: SimpleCommand, target: int
) -> None:
    expected: SimpleCommand = SimpleCommand(
        assignments=command.assignments,
        words=command.words,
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
        parse(template.format(rendered, rendered, rendered))


@given(INVALID, COMMANDS)
def test_a_malformed_source_is_invalid_syntax(
    template: str, command: SimpleCommand
) -> None:
    rendered: str = render_command(command)

    with pytest.raises(InvalidSyntax):
        parse(template.format(rendered, rendered))
