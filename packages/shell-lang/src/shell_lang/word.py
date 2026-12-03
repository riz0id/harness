from shell_lang.ast import (
    DoubleQuoted,
    Escaped,
    Literal,
    SingleQuoted,
    Word,
    WordPart,
)
from shell_lang.errors import InvalidSyntax, Unsupported

__all__: list[str] = ["parse_word"]

EXPANSIONS: dict[str, str] = {
    "$": "expansion",
    "`": "command substitution",
}
METACHARACTERS: frozenset[str] = frozenset("|&;()<> \t\n")
DOUBLE_QUOTE_ESCAPES: frozenset[str] = frozenset('$`"\\')


def unquote(word: Word) -> str:
    texts: list[str] = []

    for part in word.parts:
        match part:
            case Literal(text=text) | Escaped(text=text) | SingleQuoted(text=text):
                texts.append(text)
            case DoubleQuoted(parts=parts):
                texts.extend(inner.text for inner in parts)

    return "".join(texts)


def literal_run(source: str, start: int, end: int) -> list[Literal]:
    if start < end:
        return [Literal(text=source[start:end])]
    else:
        return []


def parse_double_quoted(source: str, start: int, end: int) -> tuple[DoubleQuoted, int]:
    parts: list[Literal | Escaped] = []
    run: int = start + 1
    index: int = start + 1

    while index < end:
        character: str = source[index]

        if character == '"':
            parts.extend(literal_run(source, run, index))
            return DoubleQuoted(parts=parts), index + 1

        if character in EXPANSIONS:
            raise Unsupported(
                source=source, position=index, construct=EXPANSIONS[character]
            )

        if character != "\\" or index + 1 >= end:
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
    :raises Unsupported: If the word holds an expansion, a command
        substitution, a line continuation or an unquoted metacharacter.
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
        elif character in EXPANSIONS:
            raise Unsupported(
                source=source, position=index, construct=EXPANSIONS[character]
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
