import re
import string
import unicodedata
from bisect import bisect_right
from collections.abc import Iterator
from typing import Any, Self, override

from lark import Token
from lark.common import LexerConf
from lark.lexer import Lexer, LexerState

__all__ = ["LexError", "TypeSpecLexer"]

KEYWORDS: frozenset[str] = frozenset(
    """
    import model scalar namespace using op enum alias is interface union
    projection else if dec const init extern internal auto extends fn true
    false return void never unknown valueof typeof statemachine macro package
    metadata env arg declare array struct record module mod sym context prop
    property scenario pub sub trait this self super keyof with implements impl
    satisfies flag partial private public protected sealed local async
    """.split()
)

PUNCTUATION: tuple[tuple[str, str], ...] = (
    ("...", "ELLIPSIS"),
    ("@@", "AT_AT"),
    ("{", "LBRACE"),
    ("}", "RBRACE"),
    ("(", "LPAR"),
    (")", "RPAR"),
    ("[", "LSQB"),
    ("]", "RSQB"),
    ("<", "LESS"),
    (">", "GREATER"),
    (",", "COMMA"),
    (";", "SEMI"),
    (":", "COLON"),
    (".", "DOT"),
    ("?", "QMARK"),
    ("=", "EQUAL"),
    ("|", "VBAR"),
    ("&", "AMP"),
    ("@", "AT"),
    ("#", "HASH"),
)

ESCAPES: dict[str, str] = {
    "r": "\r",
    "n": "\n",
    "t": "\t",
    '"': '"',
    "\\": "\\",
    "$": "$",
    "@": "@",
    "`": "`",
}

WHITESPACE: frozenset[str] = frozenset(" \t\f\v")
DIGITS: frozenset[str] = frozenset(string.digits)
NAME_START: frozenset[str] = frozenset(string.ascii_letters + "_")
NAME_CONTINUE: frozenset[str] = frozenset(string.ascii_letters + string.digits + "_")
NUMBER: re.Pattern[str] = re.compile(
    r"[+-]?(?:0x[0-9a-fA-F]+|0b[01]+|[0-9]+(?:\.[0-9]+)?(?:e[+-]?[0-9]+)?)"
)


def line_starts(text: str) -> list[int]:
    starts: list[int] = [0]
    for index, character in enumerate(text):
        if character == "\n" or (
            character == "\r" and text[index + 1 : index + 2] != "\n"
        ):
            starts.append(index + 1)
    return starts


class LexError(Exception):
    def __init__(self: Self, message: str, line: int, column: int) -> None:
        super().__init__(message)
        self.message: str = message
        self.line: int = line
        self.column: int = column


class Scanner:
    def __init__(self: Self, text: str) -> None:
        self.text: str = text
        self.offset: int = 0
        self.directive: bool = False
        self.starts: list[int] = line_starts(text)

    def tokens(self: Self) -> Iterator[Token]:
        length: int = len(self.text)
        while self.offset < length:
            character: str = self.text[self.offset]
            if character in WHITESPACE:
                self.offset = self.offset + 1
            elif character in "\r\n":
                yield from self.newline()
            elif self.text.startswith("//", self.offset):
                self.skip_line()
            elif self.text.startswith("/*", self.offset):
                yield from self.block_comment()
            elif character == '"':
                yield self.string()
            elif character == "`":
                yield self.backtick_name()
            elif character in DIGITS or self.signed_digit():
                yield self.number()
            elif character in NAME_START:
                yield self.word()
            else:
                yield self.punctuation()
        if self.directive:
            yield self.emit("NEWLINE", "", length, length)

    def signed_digit(self: Self) -> bool:
        sign: str = self.text[self.offset]
        return sign in "+-" and self.text[self.offset + 1 : self.offset + 2] in DIGITS

    def newline(self: Self) -> Iterator[Token]:
        start: int = self.offset
        width: int = 2 if self.text.startswith("\r\n", start) else 1
        self.offset = start + width
        if self.directive:
            self.directive = False
            yield self.emit("NEWLINE", "", start, self.offset)

    def skip_line(self: Self) -> None:
        end: int = self.offset
        while end < len(self.text) and self.text[end] not in "\r\n":
            end: int = end + 1
        self.offset = end

    def block_comment(self: Self) -> Iterator[Token]:
        start: int = self.offset
        end: int = self.text.find("*/", start + 2)
        if end == -1:
            raise self.error("unterminated comment", start)
        self.offset = end + 2
        if self.text.startswith("/**", start):
            yield self.emit("DOC", self.text[start + 3 : end], start, self.offset)

    def string(self: Self) -> Token:
        if self.text.startswith('"""', self.offset):
            return self.triple_string()
        return self.single_string()

    def single_string(self: Self) -> Token:
        start: int = self.offset
        end: int = self.quoted_end(start + 1, '"', "unterminated string")
        value: str = self.decode(self.text[start + 1 : end], start + 1)
        self.offset = end + 1
        return self.emit("STRING", value, start, self.offset)

    def triple_string(self: Self) -> Token:
        start: int = self.offset
        end: int = self.triple_end(start + 3)
        value: str = self.triple_value(self.text[start + 3 : end], start)
        self.offset = end + 3
        return self.emit("STRING", value, start, self.offset)

    def triple_end(self: Self, begin: int) -> int:
        position: int = begin
        while position < len(self.text):
            if self.text.startswith('"""', position):
                return position
            if self.text[position] == "\\":
                position: int = position + 2
            else:
                position: int = position + 1
        raise self.error("unterminated triple-quoted string", begin - 3)

    def triple_value(self: Self, raw: str, start: int) -> str:
        lines: list[str] = raw.replace("\r\n", "\n").split("\n")
        closing: str = lines[-1]
        if len(lines) < 2 or lines[0].strip(" \t\f") != "":
            raise self.error("triple-quoted string must start with a line break", start)
        if closing.strip(" \t\f") != "":
            raise self.error("triple-quoted string must end on its own line", start)
        body: list[str] = []
        for line in lines[1:-1]:
            if line.startswith(closing):
                body.append(line[len(closing) :])
            elif line.strip(" \t\f") == "":
                body.append("")
            else:
                raise self.error(
                    "triple-quoted line is not indented like the closing delimiter",
                    start,
                )
        return self.decode("\n".join(body), start)

    def quoted_end(self: Self, begin: int, quote: str, message: str) -> int:
        position: int = begin
        while position < len(self.text):
            character: str = self.text[position]
            if character == quote:
                return position
            if character in "\r\n":
                break
            if character == "\\":
                if position + 1 >= len(self.text) or self.text[position + 1] in "\r\n":
                    break
                position: int = position + 2
            else:
                position: int = position + 1
        raise self.error(message, begin - 1)

    def decode(self: Self, raw: str, start: int) -> str:
        pieces: list[str] = []
        position: int = 0
        while position < len(raw):
            character: str = raw[position]
            if character == "\\":
                escaped: str = raw[position + 1 : position + 2]
                if escaped not in ESCAPES:
                    raise self.error("invalid escape sequence", start)
                pieces.append(ESCAPES[escaped])
                position: int = position + 2
            else:
                pieces.append(character)
                position: int = position + 1
        return "".join(pieces)

    def backtick_name(self: Self) -> Token:
        start: int = self.offset
        end: int = self.quoted_end(start + 1, "`", "unterminated backtick identifier")
        decoded: str = self.decode(self.text[start + 1 : end], start + 1)
        value: str = unicodedata.normalize("NFC", decoded)
        self.offset = end + 1
        return self.emit("NAME", value, start, self.offset)

    def number(self: Self) -> Token:
        start: int = self.offset
        match: re.Match[str] | None = NUMBER.match(self.text, start)
        if match is None:
            raise self.error("invalid number", start)
        self.offset = match.end()
        return self.emit("NUMBER", match.group(0), start, self.offset)

    def word(self: Self) -> Token:
        start: int = self.offset
        end: int = start
        while end < len(self.text) and self.text[end] in NAME_CONTINUE:
            end: int = end + 1
        value: str = self.text[start:end]
        self.offset = end
        token_type: str = value.upper() if value in KEYWORDS else "NAME"
        return self.emit(token_type, value, start, end)

    def punctuation(self: Self) -> Token:
        start: int = self.offset
        for literal, token_type in PUNCTUATION:
            if self.text.startswith(literal, start):
                self.offset = start + len(literal)
                if token_type == "HASH":
                    self.directive = True
                return self.emit(token_type, literal, start, self.offset)
        raise self.error("invalid character", start)

    def locate(self: Self, offset: int) -> tuple[int, int]:
        index: int = bisect_right(self.starts, offset)
        return index, offset - self.starts[index - 1] + 1

    def emit(self: Self, token_type: str, value: str, start: int, end: int) -> Token:
        begin: tuple[int, int] = self.locate(start)
        finish: tuple[int, int] = self.locate(end)
        return Token(
            token_type, value, start, begin[0], begin[1], finish[0], finish[1], end
        )

    def error(self: Self, message: str, offset: int) -> LexError:
        position: tuple[int, int] = self.locate(offset)
        return LexError(message, position[0], position[1])


class TypeSpecLexer(Lexer):
    __future_interface__: int = 2

    def __init__(self: Self, lexer_conf: LexerConf) -> None:
        self.lexer_conf: LexerConf = lexer_conf

    @override
    def lex(self: Self, lexer_state: LexerState, parser_state: Any) -> Iterator[Token]:
        yield from Scanner(lexer_state.text.text).tokens()
