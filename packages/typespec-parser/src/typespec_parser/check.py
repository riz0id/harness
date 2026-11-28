from collections.abc import Iterator

from typespec_parser.nodes import (
    Alias,
    Annotated,
    AugmentDecorator,
    Enum,
    File,
    Import,
    Interface,
    Model,
    Namespace,
    Node,
    Operation,
    Reference,
    Scalar,
    Span,
    Spread,
    TemplateParameter,
    Union,
    Using,
)

__all__ = ["first_violation"]

type Violation = tuple[str, Span]

KNOWN_DIRECTIVES: frozenset[str] = frozenset({"deprecated", "suppress"})


def first_violation(file: File) -> Violation | None:
    return next(violations(file), None)


def violations(file: File) -> Iterator[Violation]:
    seen_using_or_declaration: bool = False
    seen_declaration: bool = False
    seen_blockless: bool = False
    for item in file.items:
        if isinstance(item, Import):
            if seen_using_or_declaration:
                yield (
                    "import must precede using statements and declarations",
                    item.span,
                )
        elif isinstance(item, Using):
            seen_using_or_declaration: bool = True
        elif isinstance(item, AugmentDecorator):
            yield from node_violations(item)
        else:
            if isinstance(item, Namespace) and item.items is None:
                if seen_declaration:
                    yield ("blockless namespace must precede declarations", item.span)
                if seen_blockless:
                    yield ("only one blockless namespace is allowed", item.span)
                seen_blockless: bool = True
            seen_using_or_declaration: bool = True
            seen_declaration: bool = True
            yield from node_violations(item)


def node_violations(node: Node) -> Iterator[Violation]:
    if isinstance(node, AugmentDecorator):
        if not node.arguments or not isinstance(node.arguments[0], Reference):
            yield ("augment decorator target must be a reference", node.span)
    if isinstance(node, Annotated):
        for directive in node.directives:
            if directive.name not in KNOWN_DIRECTIVES:
                yield (f"unknown directive '{directive.name}'", directive.span)
    if isinstance(node, Alias) and node.decorators:
        yield ("decorators are not allowed on aliases", node.span)
    if isinstance(node, Spread) and node.decorators:
        yield ("decorators are not allowed on spreads", node.span)
    if isinstance(node, (Model, Scalar, Union, Interface, Operation, Alias)):
        yield from default_violations(node.template_parameters)
    if isinstance(node, Namespace):
        for item in node.items or []:
            if isinstance(item, Import):
                yield ("import must be at the top level", item.span)
            elif isinstance(item, Namespace) and item.items is None:
                yield ("blockless namespace must be at the top level", item.span)
            yield from node_violations(item)
    if isinstance(node, Model):
        for member in node.members or []:
            yield from node_violations(member)
    if isinstance(node, Enum):
        for member in node.members:
            yield from node_violations(member)
    if isinstance(node, Union):
        for variant in node.variants:
            yield from node_violations(variant)
    if isinstance(node, Interface):
        for operation in node.operations:
            yield from node_violations(operation)


def default_violations(parameters: list[TemplateParameter]) -> Iterator[Violation]:
    defaulted: bool = False
    for parameter in parameters:
        if parameter.default is not None:
            defaulted: bool = True
        elif defaulted:
            yield (
                "template parameter without a default follows one with a default",
                parameter.span,
            )
