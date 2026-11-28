from dataclasses import dataclass

OPERATOR_END: str = " \t\n;&|<>()"


@dataclass
class HereBody:
    delimiter: str
    quoted: bool
    body: str


@dataclass
class Stripped:
    text: str
    origin: list[int]
    bodies: list[HereBody]


def read_word(source: str, start: int) -> tuple[str, bool, int]:
    quoted: bool = False
    word: list[str] = []
    cursor: int = start
    while cursor < len(source) and source[cursor] not in OPERATOR_END:
        character: str = source[cursor]
        if character in "'\"":
            quoted = True
            closing: int = source.find(character, cursor + 1)
            end: int = closing if closing >= 0 else len(source)
            word.append(source[cursor + 1 : end])
            cursor = min(end + 1, len(source))
        elif character == "\\":
            quoted = True
            word.append(source[cursor + 1 : cursor + 2])
            cursor = min(cursor + 2, len(source))
        else:
            word.append(character)
            cursor = cursor + 1
    return "".join(word), quoted, cursor


def read_body(
    source: str, start: int, delimiter: str, strip_tabs: bool
) -> tuple[str, int]:
    lines: list[str] = []
    cursor: int = start
    while cursor < len(source):
        newline: int = source.find("\n", cursor)
        end: int = newline if newline >= 0 else len(source)
        raw: str = source[cursor:end]
        line: str = raw.lstrip("\t") if strip_tabs else raw
        cursor = min(end + 1, len(source))
        if line == delimiter:
            return "".join(text + "\n" for text in lines), cursor
        lines.append(line)
    return "".join(text + "\n" for text in lines), cursor


def scan(source: str) -> Stripped:
    text: list[str] = []
    origin: list[int] = []
    bodies: list[HereBody] = []
    pending: list[tuple[str, bool, bool]] = []
    position: int = 0
    quote: str = ""

    def keep(start: int, stop: int) -> None:
        for index in range(start, stop):
            text.append(source[index])
            origin.append(index)

    while position < len(source):
        character: str = source[position]
        if quote == "'":
            keep(position, position + 1)
            quote = "" if character == "'" else quote
            position = position + 1
        elif quote == '"':
            if character == "\\" and position + 1 < len(source):
                keep(position, position + 2)
                position = position + 2
            else:
                keep(position, position + 1)
                quote = "" if character == '"' else quote
                position = position + 1
        elif character in "'\"":
            quote = character
            keep(position, position + 1)
            position = position + 1
        elif character == "\\":
            stop: int = min(position + 2, len(source))
            keep(position, stop)
            position = stop
        elif character == "#" and (position == 0 or source[position - 1] in " \t\n"):
            newline: int = source.find("\n", position)
            comment_end: int = len(source) if newline < 0 else newline
            keep(position, comment_end)
            position = comment_end
        elif source.startswith("<<<", position):
            keep(position, position + 3)
            position = position + 3
        elif source.startswith("<<", position):
            strip_tabs: bool = source.startswith("<<-", position)
            operator_end: int = position + (3 if strip_tabs else 2)
            rest: str = source[operator_end:]
            blanks: int = len(rest) - len(rest.lstrip(" \t"))
            parsed: tuple[str, bool, int] = read_word(source, operator_end + blanks)
            pending.append((parsed[0], parsed[1], strip_tabs))
            keep(position, parsed[2])
            position = parsed[2]
        elif character == "\n":
            keep(position, position + 1)
            position = position + 1
            for delimiter, quoted, strip in pending:
                read: tuple[str, int] = read_body(source, position, delimiter, strip)
                bodies.append(HereBody(delimiter, quoted, read[0]))
                position = read[1]
            pending.clear()
        else:
            keep(position, position + 1)
            position = position + 1

    for delimiter, quoted, strip in pending:
        bodies.append(HereBody(delimiter, quoted, ""))
    origin.append(len(source))
    return Stripped(text="".join(text), origin=origin, bodies=bodies)


def original_position(stripped: Stripped, position: int) -> int:
    return stripped.origin[min(position, len(stripped.origin) - 1)]
