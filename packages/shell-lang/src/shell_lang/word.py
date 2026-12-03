from shell_lang.ast import (
    DoubleQuoted,
    Escaped,
    Literal,
    SingleQuoted,
    Variable,
    Word,
    WordPart,
)
from shell_lang.errors import InvalidSyntax, Unsupported

__all__: list[str] = ["is_name", "parse_word"]

METACHARACTERS: frozenset[str] = frozenset("|&;()<> \t\n")
DOUBLE_QUOTE_ESCAPES: frozenset[str] = frozenset('$`"\\')
NAME_START: frozenset[str] = frozenset(
    "_abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
)
NAME_CHARACTERS: frozenset[str] = NAME_START | frozenset("0123456789")
SPECIAL_PARAMETERS: frozenset[str] = frozenset("$#@*!-0123456789")
STATUS: str = "?"


def is_name(text: str) -> bool:
    """
    Check that *text* is a variable name: a letter or underscore followed by
    letters, digits and underscores.

    :param text: The text to check.
    :type text: str
    :returns: :data:`True` if *text* is a variable name.
    :rtype: bool
    """

    return (
        len(text) > 0
        and text[0] in NAME_START
        and all(character in NAME_CHARACTERS for character in text)
    )


def literal_run(source: str, start: int, end: int) -> list[Literal]:
    if start < end:
        return [Literal(text=source[start:end])]
    else:
        return []


def parse_variable(source: str, start: int, end: int) -> tuple[Variable | None, int]:
    following: str = source[start + 1] if start + 1 < end else ""

    if following == STATUS:
        return Variable(name=STATUS), start + 2

    if following == "{":
        close: int = source.find("}", start + 2, end)
        name: str = source[start + 2 : close]

        if close == -1 or not (is_name(name) or name == STATUS):
            raise Unsupported(source=source, position=start, construct="expansion")

        return Variable(name=name), close + 1

    if following == "(":
        raise Unsupported(
            source=source, position=start, construct="command substitution"
        )

    if following in SPECIAL_PARAMETERS:
        raise Unsupported(source=source, position=start, construct="expansion")

    if following in NAME_START:
        index: int = start + 1

        while index < end and source[index] in NAME_CHARACTERS:
            index: int = index + 1

        return Variable(name=source[start + 1 : index]), index

    return None, start + 1


def parse_double_quoted(source: str, start: int, end: int) -> tuple[DoubleQuoted, int]:
    parts: list[Literal | Escaped | Variable] = []
    run: int = start + 1
    index: int = start + 1

    while index < end:
        character: str = source[index]

        if character == '"':
            parts.extend(literal_run(source, run, index))
            return DoubleQuoted(parts=parts), index + 1

        if character == "`":
            raise Unsupported(
                source=source, position=index, construct="command substitution"
            )

        if character == "$":
            variable, after = parse_variable(source, index, end)

            if variable is not None:
                parts.extend(literal_run(source, run, index))
                parts.append(variable)
                run: int = after

            index: int = after
        elif character != "\\" or index + 1 >= end:
            index: int = index + 1
        elif source[index + 1] == "\n":
            raise Unsupported(
                source=source, position=index, construct="line continuation in a word"
            )
        elif source[index + 1] in DOUBLE_QUOTE_ESCAPES:
            parts.extend(literal_run(source, run, index))
            parts.append(Escaped(text=source[index + 1]))
            index: int = index + 2
            run: int = index
        else:
            index: int = index + 2

    raise InvalidSyntax(source=source, position=start)


def parse_word(source: str, start: int, end: int) -> Word:
    """
    Parse the word that *source* holds from *start* up to *end*.

    The word is split into the parts that its quoting gives it. Unquoted text
    is a :class:`~shell_lang.ast.Literal`, a character after a backslash is an
    :class:`~shell_lang.ast.Escaped`, and text between single or double quotes
    is a :class:`~shell_lang.ast.SingleQuoted` or a
    :class:`~shell_lang.ast.DoubleQuoted`. Between double quotes a backslash
    escapes only ``$``, a backquote, ``"`` and a backslash, and is literal text
    before any other character.

    Outside single quotes, ``$NAME``, ``${NAME}`` and ``$?`` are a
    :class:`~shell_lang.ast.Variable`. A ``$`` that starts none of them, nor
    another expansion, is literal text.

    :param source: The source that holds the word.
    :type source: str
    :param start: The offset of the first character of the word.
    :type start: int
    :param end: The offset one past the last character of the word.
    :type end: int
    :returns: The word, with at least one part.
    :rtype: ~shell_lang.ast.Word
    :raises InvalidSyntax: If the word is empty, a quote is not closed, or the
        word ends with a backslash.
    :raises Unsupported: If the word holds an expansion other than a variable,
        a command substitution, a line continuation or an unquoted
        metacharacter.
    """

    parts: list[WordPart] = []
    run: int = start
    index: int = start

    while index < end:
        character: str = source[index]

        if character == "\\":
            if index + 1 >= end:
                raise InvalidSyntax(source=source, position=index)

            if source[index + 1] == "\n":
                raise Unsupported(
                    source=source,
                    position=index,
                    construct="line continuation in a word",
                )

            parts.extend(literal_run(source, run, index))
            parts.append(Escaped(text=source[index + 1]))
            index: int = index + 2
            run: int = index
        elif character == "'":
            close: int = source.find("'", index + 1, end)

            if close == -1:
                raise InvalidSyntax(source=source, position=index)

            parts.extend(literal_run(source, run, index))
            parts.append(SingleQuoted(text=source[index + 1 : close]))
            index: int = close + 1
            run: int = index
        elif character == '"':
            parts.extend(literal_run(source, run, index))
            quoted, index = parse_double_quoted(source, index, end)
            parts.append(quoted)
            run: int = index
        elif character == "$":
            variable, after = parse_variable(source, index, end)

            if variable is not None:
                parts.extend(literal_run(source, run, index))
                parts.append(variable)
                run: int = after

            index: int = after
        elif character == "`":
            raise Unsupported(
                source=source, position=index, construct="command substitution"
            )
        elif character in METACHARACTERS:
            raise Unsupported(
                source=source, position=index, construct=f"{character!r} in a word"
            )
        else:
            index: int = index + 1

    parts.extend(literal_run(source, run, index))

    if len(parts) == 0:
        raise InvalidSyntax(source=source, position=start)

    return Word(parts=parts)
