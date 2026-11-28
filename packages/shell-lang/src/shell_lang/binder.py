from collections.abc import Iterator
from dataclasses import dataclass
from itertools import count

from lark import Token, Tree

from shell_lang.parser import parse
from shell_lang.scopes import Binding, Scope, ScopeSet, resolve


class UnboundVariableError(Exception):
    pass


@dataclass
class FunctionRef:
    binding: Binding


@dataclass
class CommandRef:
    name: str


@dataclass
class VariableRef:
    binding: Binding
    assigns: bool


@dataclass
class EnvRef:
    name: str
    assigns: bool


@dataclass
class Occurrence:
    node: Tree[Token] | Token
    result: FunctionRef | CommandRef | VariableRef | EnvRef


def is_environment(name: str) -> bool:
    return name == name.upper()


def command_result(
    name: str, found: Binding | None, functions: list[Binding]
) -> FunctionRef | CommandRef:
    if found is not None and any(found is function for function in functions):
        return FunctionRef(found)
    return CommandRef(name)


def bind(source: str) -> list[Occurrence]:
    root: Tree[Token] = parse(source)
    fresh: Iterator[int] = count(1)
    functions: list[Binding] = []
    variables: list[Binding] = []
    commands: list[tuple[Tree[Token], str, ScopeSet]] = []
    reads: list[tuple[Tree[Token], str, ScopeSet]] = []
    occurrences: list[Occurrence] = []

    def text(node: Tree[Token] | Token) -> str:
        if isinstance(node, Token):
            return str(node)
        return source[node.meta.start_pos : node.meta.end_pos]

    def assign(node: Token, name: str, scopes: ScopeSet) -> None:
        if is_environment(name):
            occurrences.append(Occurrence(node, EnvRef(name, True)))
            return
        found: Binding | None = resolve(name, scopes, variables)
        if found is None:
            found = Binding(name, scopes, node)
            variables.append(found)
        occurrences.append(Occurrence(node, VariableRef(found, True)))

    def read(node: Tree[Token],name: str, scopes: ScopeSet) -> None:
        if is_environment(name):
            occurrences.append(Occurrence(node, EnvRef(name, False)))
        else:
            reads.append((node, name, scopes))

    def visit(node: Tree[Token],scopes: ScopeSet) -> None:
        match node.data:
            case "function_definition":
                inner: ScopeSet = scopes | frozenset({Scope(next(fresh))})
                for child in node.children:
                    if isinstance(child, Tree):
                        if child.data == "function_name":
                            functions.append(Binding(text(child), scopes, child))
                        else:
                            visit(child, inner)
            case "simple_command":
                for child in node.children:
                    if isinstance(child, Tree):
                        if child.data == "command_word":
                            commands.append((child, text(child), scopes))
                        visit(child, scopes)
            case "variable_expansion":
                for child in node.children:
                    if isinstance(child, Tree):
                        read(child, text(child), scopes)
            case "variable_assignment":
                for child in node.children:
                    if isinstance(child, Token) and child.type == "ASSIGN_NAME":
                        assign(child, str(child)[:-1], scopes)
                    elif isinstance(child, Tree):
                        visit(child, scopes)
            case _:
                for child in node.children:
                    if isinstance(child, Tree):
                        visit(child, scopes)

    visit(root, frozenset({Scope(0)}))
    namespace: list[Binding] = functions + variables
    for node, name, scopes in reads:
        found: Binding | None = resolve(name, scopes, namespace)
        if found is None:
            raise UnboundVariableError(name)
        occurrences.append(Occurrence(node, VariableRef(found, False)))
    for node, name, scopes in commands:
        found_command: Binding | None = resolve(name, scopes, namespace)
        occurrences.append(
            Occurrence(node, command_result(name, found_command, functions))
        )
    return occurrences
