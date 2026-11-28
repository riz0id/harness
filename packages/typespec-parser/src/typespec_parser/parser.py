from importlib.resources import files
from typing import Self

from lark import Lark, Token, Tree, UnexpectedInput

from typespec_parser.check import first_violation
from typespec_parser.lexer import LexError, TypeSpecLexer
from typespec_parser.nodes import File, Span
from typespec_parser.transform import build

__all__ = ["ParseError", "parse"]

GRAMMAR: str = (
    files("typespec_parser").joinpath("grammar.lark").read_text(encoding="utf-8")
)

PARSER: Lark = Lark(
    GRAMMAR, parser="lalr", lexer=TypeSpecLexer, propagate_positions=True
)


class ParseError(Exception):
    def __init__(self: Self, message: str, line: int, column: int) -> None:
        super().__init__(message)
        self.message: str = message
        self.line: int = line
        self.column: int = column


def parse(source: str) -> File:
    try:
        tree: Tree[Token] = PARSER.parse(source)
    except LexError as error:
        raise ParseError(error.message, error.line, error.column) from error
    except UnexpectedInput as error:
        raise ParseError(str(error), error.line, error.column) from error
    file: File = build(tree)
    violation: tuple[str, Span] | None = first_violation(file)
    if violation is not None:
        span: Span = violation[1]
        raise ParseError(violation[0], span.start_line, span.start_column)
    return file
