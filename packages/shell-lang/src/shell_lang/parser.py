from typing import Self

from lark import Lark, LarkError, Token, Tree, UnexpectedInput

from shell_lang.grammar import GRAMMAR
from shell_lang.heredoc import original_position, scan

PARSER: Lark = Lark(
    GRAMMAR, parser="earley", lexer="dynamic", propagate_positions=True
)


class ParseError(Exception):
    def __init__(self: Self, message: str, position: int) -> None:
        super().__init__(message)
        self.position: int = position


def parse(source: str) -> Tree[Token]:
    stripped = scan(source)
    try:
        tree: Tree[Token] = PARSER.parse(stripped.text)
    except LarkError as error:
        position: int = len(stripped.text)
        if isinstance(error, UnexpectedInput) and error.pos_in_stream is not None:
            position = int(error.pos_in_stream)
        if position < 0:
            raise ParseError(str(error), position) from error
        raise ParseError(str(error), original_position(stripped, position)) from error
    return tree
