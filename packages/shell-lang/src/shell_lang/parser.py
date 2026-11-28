from typing import Self

from lark import Lark, LarkError, Token, Tree, UnexpectedInput

from shell_lang.grammar import GRAMMAR

PARSER: Lark = Lark(
    GRAMMAR, parser="earley", lexer="dynamic", propagate_positions=True
)


class ParseError(Exception):
    def __init__(self: Self, message: str, position: int) -> None:
        super().__init__(message)
        self.position: int = position


def parse(source: str) -> Tree[Token]:
    try:
        tree: Tree[Token] = PARSER.parse(source)
    except LarkError as error:
        position: int = len(source)
        if isinstance(error, UnexpectedInput) and error.pos_in_stream is not None:
            position = int(error.pos_in_stream)
        raise ParseError(str(error), position) from error
    return tree
