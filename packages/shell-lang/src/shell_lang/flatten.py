from dataclasses import dataclass

from lark import Token, Tree


@dataclass
class Item:
    kind: str
    node: Tree[Token] | Token | None
    text: str


TOKEN_KINDS: dict[str, str] = {
    "SEP": "sep",
    "DSEMI": "dsemi",
    "PIPE": "pipe",
    "ANDOR": "andor",
    "BG": "bg",
    "TEST_OPEN": "test_open",
    "TEST_CLOSE": "test_close",
    "TEST_LPAR": "lpar",
    "TEST_RPAR": "rpar",
    "CASE_RPAR": "caseclose",
}

CHILDREN_ONLY: set[str] = {
    "start",
    "block",
    "line",
    "tail",
    "statement",
    "pipeline",
    "command",
    "assignment_list",
    "argument",
    "simple_command",
    "test_form",
    "test_item",
    "case_head",
}


def flatten(node: Tree[Token]) -> list[Item]:
    items: list[Item] = []
    emit(node, items)
    return items


def emit(node: Tree[Token] | Token, items: list[Item]) -> None:
    if isinstance(node, Token):
        emit_token(node, items)
        return
    if node.data in CHILDREN_ONLY:
        for child in node.children:
            emit(child, items)
        return
    match node.data:
        case "word" | "command_word":
            items.append(Item("word", node, ""))
        case "function_name":
            items.append(Item("fname", node, ""))
        case "variable_assignment":
            items.append(Item("assign", node, ""))
        case "redirection" | "plain_redirect":
            items.append(Item("redir", node, ""))
        case "grouping":
            items.append(Item("open", None, "("))
            for child in node.children:
                emit(child, items)
            items.append(Item("close", None, ")"))
        case "function_head":
            for child in node.children:
                if isinstance(child, Tree) and child.data == "function_name":
                    emit(child, items)
                    items.append(Item("funcparens", None, "()"))
                else:
                    emit(child, items)
        case _:
            raise ValueError(f"cannot flatten {node.data}")


def emit_token(token: Token, items: list[Item]) -> None:
    if token.type in ("SPACE", "COMMENT"):
        return
    if token.type == "SEP":
        items.append(Item("sep", token, "\n" if str(token) == "\n" else ";"))
        return
    if token.type == "BG":
        items.append(Item("bg", token, "&"))
        return
    if token.type in TOKEN_KINDS:
        items.append(Item(TOKEN_KINDS[token.type], token, str(token)))
        return
    raise ValueError(f"cannot flatten token {token.type}")
