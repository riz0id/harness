from shell_lang.forms import (
    Arith,
    Arm,
    Assign,
    Case,
    Clause,
    Command,
    Concat,
    DoubleQuoted,
    Dup,
    EnvRef,
    For,
    Function,
    FunctionRef,
    Grouping,
    Group,
    Here,
    If,
    Literal,
    Param,
    Pipeline,
    Redirect,
    Script,
    Simple,
    SingleQuoted,
    Special,
    Statement,
    Subst,
    Test,
    Until,
    Variable,
    VariableRef,
    While,
    Word,
)

ESCAPE_CHARACTERS: str = " \t\n;&|<>()$'\"\\"
TEST_OPERATORS: set[str] = {"&&", "||", "|", "(", ")"}


def render(script: Script) -> str:
    return render_statements(script.statements)


def render_statements(statements: list[Statement]) -> str:
    result: list[str] = []
    for statement in statements:
        result.append(render_statement(statement))
        result.append("\n" if heredocs_of(statement) else "; ")
    if result:
        result.pop()
    return "".join(result)


def render_statement(statement: Statement) -> str:
    parts: list[str] = []
    for position, pipeline in enumerate(statement.pipelines):
        if position > 0:
            parts.append(" " + statement.operators[position - 1] + " ")
        parts.append(render_pipeline(pipeline))
    if statement.background:
        parts.append(" &")
    text: str = "".join(parts)
    for document in heredocs_of(statement):
        text = text + "\n" + document.body + document.delimiter
    return text


def heredocs_of(statement: Statement) -> list[Here]:
    found: list[Here] = []
    for pipeline in statement.pipelines:
        for command in pipeline.commands:
            if isinstance(command, Simple):
                for redirect in command.redirects:
                    if isinstance(redirect, Redirect) and isinstance(redirect.target, Here):
                        found.append(redirect.target)
    return found


def render_pipeline(pipeline: Pipeline) -> str:
    text: str = " | ".join(render_command(command) for command in pipeline.commands)
    return "! " + text if pipeline.negate else text


def render_group(body: Script) -> str:
    inner: str = render_statements(body.statements)
    if not inner:
        return "{ }"
    return "{ " + inner + "; }"


def render_command(command: Command) -> str:
    match command:
        case Simple():
            return render_simple(command)
        case Grouping():
            return "(" + render(command.body) + ")"
        case Group():
            return render_group(command.body)
        case Function():
            return command.binding.name + "() " + render_group(command.body)
        case If():
            return render_if(command.clauses, command.otherwise)
        case For():
            head: str = "for " + command.ref.binding.name
            if command.words is not None:
                head = head + " in " + " ".join(render_word(word) for word in command.words)
            return head + "; do " + render(command.body) + "; done"
        case While():
            return "while " + render(command.condition) + "; do " + render(command.body) + "; done"
        case Until():
            return "until " + render(command.condition) + "; do " + render(command.body) + "; done"
        case Case():
            arms: str = " ".join(render_arm(arm) for arm in command.arms)
            return "case " + render_word(command.word) + " in " + arms + " esac"
        case Test():
            return "[[ " + " ".join(render_test_item(item) for item in command.items) + " ]]"
        case _:
            raise ValueError("cannot render command")


def render_if(clauses: list[Clause], otherwise: Script | None) -> str:
    parts: list[str] = [
        "if " + render(clause.condition) + "; then " + render(clause.body)
        for clause in clauses[:1]
    ]
    parts.extend(
        "elif " + render(clause.condition) + "; then " + render(clause.body)
        for clause in clauses[1:]
    )
    if otherwise is not None:
        parts.append("else " + render(otherwise))
    return "; ".join(parts) + "; fi"


def render_arm(arm: Arm) -> str:
    patterns: str = " | ".join(render_word(pattern) for pattern in arm.patterns)
    return patterns + ") " + render(arm.body) + ";;"


def render_test_item(item: Word) -> str:
    if isinstance(item, Literal) and item.text in TEST_OPERATORS:
        return item.text
    return render_word(item)


def render_simple(command: Simple) -> str:
    parts: list[str] = [render_assign(assign) for assign in command.assigns]
    if command.command is not None:
        name: str = (
            command.command.binding.name
            if isinstance(command.command, FunctionRef)
            else command.command.name
        )
        parts.append(name)
    parts.extend(render_word(arg) for arg in command.args)
    parts.extend(render_redirect(redirect) for redirect in command.redirects)
    return " ".join(parts)


def render_assign(assign: Assign) -> str:
    value: str = render_word(assign.value) if assign.value is not None else ""
    return reference_name(assign.ref) + "=" + value


def render_redirect(redirect: Redirect | Dup) -> str:
    if isinstance(redirect, Dup):
        default: int = 0 if redirect.op.startswith("<") else 1
        prefix: str = "" if redirect.fd == default else str(redirect.fd)
        return prefix + redirect.op + str(redirect.target)
    default_fd: int = 0 if redirect.op.startswith("<") else 1
    prefix_fd: str = "" if redirect.fd == default_fd else str(redirect.fd)
    if isinstance(redirect.target, Here):
        quoted: str = redirect.target.delimiter if redirect.target.expand else "'" + redirect.target.delimiter + "'"
        return prefix_fd + redirect.op + quoted
    return prefix_fd + redirect.op + " " + render_word(redirect.target)


def reference_name(ref: VariableRef | EnvRef | None) -> str:
    if ref is None:
        raise ValueError("unresolved reference")
    if isinstance(ref, VariableRef):
        return ref.binding.name
    return ref.name


def escape(text: str) -> str:
    result: list[str] = []
    for index, character in enumerate(text):
        if character in ESCAPE_CHARACTERS or (index == 0 and character == "#"):
            result.append("\\")
        result.append(character)
    return "".join(result)


def render_word(word: Word) -> str:
    match word:
        case Literal():
            return escape(word.text)
        case SingleQuoted():
            return "'" + word.text + "'"
        case DoubleQuoted():
            return '"' + "".join(render_quoted(part) for part in word.parts) + '"'
        case Concat():
            return "".join(render_word(part) for part in word.parts)
        case Variable():
            return "$" + reference_name(word.ref)
        case Special():
            return "$" + word.name
        case Param():
            name: str = reference_name(word.ref) if word.ref is not None else word.name
            tail: str = word.op + render_word(word.word) if word.word is not None else word.op
            return "${" + name + tail + "}"
        case Arith():
            return "$((" + word.text + "))"
        case Subst():
            return "$(" + render(word.script) + ")"
        case _:
            raise ValueError("cannot render word")


def render_quoted(part: Word) -> str:
    if isinstance(part, Literal):
        return part.text
    return render_word(part)
