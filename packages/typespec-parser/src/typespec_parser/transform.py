from dataclasses import dataclass
from typing import Any, Self

from lark import Token, Transformer, Tree, v_args
from lark.tree import Meta

from typespec_parser.nodes import (
    Alias,
    Annotated,
    ArrayType,
    AugmentDecorator,
    BooleanLiteral,
    BuiltinType,
    Decorator,
    Directive,
    Enum,
    EnumMember,
    Expression,
    File,
    Import,
    Interface,
    IntersectionType,
    Model,
    ModelExpression,
    ModelProperty,
    Namespace,
    NamedArgument,
    Node,
    NumericLiteral,
    Operation,
    Parameter,
    ParenType,
    Reference,
    Scalar,
    Signature,
    Span,
    Spread,
    StringLiteral,
    TemplateParameter,
    TupleType,
    Union,
    UnionType,
    UnionVariant,
    Using,
)

__all__ = ["build"]


@dataclass(kw_only=True)
class Parts:
    docs: list[str]
    decorators: list[Decorator]
    directives: list[Directive]
    rest: list[object]


def span_of(meta: Meta) -> Span:
    if meta.empty:
        return Span(start_line=1, start_column=1, end_line=1, end_column=1)
    return Span(
        start_line=meta.line,
        start_column=meta.column,
        end_line=meta.end_line,
        end_column=meta.end_column,
    )


def literal_of(span: Span, token: Token) -> Expression:
    if token.type == "STRING":
        return StringLiteral(span=span, value=token.value)
    if token.type == "NUMBER":
        return NumericLiteral(span=span, raw=token.value)
    return BooleanLiteral(span=span, value=token.type == "TRUE")


def split_annotations(children: list[Any]) -> Parts:
    docs: list[str] = []
    decorators: list[Decorator] = []
    directives: list[Directive] = []
    rest: list[object] = []
    for child in children:
        if isinstance(child, Token) and child.type == "DOC":
            docs.append(child.value)
        elif isinstance(child, Decorator):
            decorators.append(child)
        elif isinstance(child, Directive):
            directives.append(child)
        else:
            rest.append(child)
    return Parts(docs=docs, decorators=decorators, directives=directives, rest=rest)


def apply_annotations(node: Annotated, parts: Parts) -> None:
    node.docs = parts.docs
    node.decorators = parts.decorators
    node.directives = parts.directives


def arguments_of(children: list[Any]) -> list[Expression]:
    for child in children:
        if isinstance(child, list):
            return [argument for argument in child if isinstance(argument, Expression)]
    return []


def template_of(children: list[object]) -> list[TemplateParameter]:
    for child in children:
        if isinstance(child, tuple):
            return [item for item in child if isinstance(item, TemplateParameter)]
    return []


def operation_of(span: Span, children: list[object]) -> Operation:
    name: str = ""
    parameters: list[Parameter] = []
    return_type: Expression | None = None
    is_target: Reference | None = None
    for child in children:
        if isinstance(child, Token) and child.type == "NAME":
            name: str = str(child.value)
        elif isinstance(child, Signature):
            parameters: list[Parameter] = child.parameters
            return_type: Expression | None = child.return_type
        elif isinstance(child, Reference):
            is_target: Reference | None = child
    return Operation(
        span=span,
        name=name,
        template_parameters=template_of(children),
        parameters=parameters,
        return_type=return_type,
        is_target=is_target,
    )


@v_args(meta=True)
class Build(Transformer[Token, Any]):
    def start(self: Self, meta: Meta, children: list[Any]) -> File:
        return File(
            span=span_of(meta),
            items=[child for child in children if isinstance(child, Node)],
        )

    def import_decl(self: Self, meta: Meta, children: list[Any]) -> Import:
        return Import(span=span_of(meta), path=children[1].value)

    def using_decl(self: Self, meta: Meta, children: list[Any]) -> Using:
        return Using(span=span_of(meta), names=children[1])

    def augment(self: Self, meta: Meta, children: list[Any]) -> AugmentDecorator:
        return AugmentDecorator(
            span=span_of(meta),
            names=children[1],
            arguments=arguments_of(children),
        )

    def declaration(self: Self, meta: Meta, children: list[Any]) -> Node:
        parts: Parts = split_annotations(children)
        node: Annotated = next(
            item for item in parts.rest if isinstance(item, Annotated)
        )
        apply_annotations(node, parts)
        return node

    def decorator(self: Self, meta: Meta, children: list[Any]) -> Decorator:
        return Decorator(
            span=span_of(meta),
            names=children[1],
            arguments=arguments_of(children),
        )

    def directive(self: Self, meta: Meta, children: list[Any]) -> Directive:
        return Directive(
            span=span_of(meta),
            name=children[1].value,
            arguments=[
                child.value for child in children[2:] if child.type != "NEWLINE"
            ],
        )

    def call_args(self: Self, meta: Meta, children: list[Any]) -> list[Expression]:
        return [child for child in children if isinstance(child, Expression)]

    def namespace_decl(self: Self, meta: Meta, children: list[Any]) -> Namespace:
        blockless: bool = (
            isinstance(children[-1], Token) and children[-1].type == "SEMI"
        )
        items: list[Node] | None = None
        if not blockless:
            items: list[Node] | None = [
                child for child in children[2:-1] if isinstance(child, Node)
            ]
        return Namespace(
            span=span_of(meta),
            names=children[1],
            items=items,
        )

    def model_decl(self: Self, meta: Meta, children: list[Any]) -> Model:
        extends: Expression | None = None
        is_target: Expression | None = None
        members: list[Node] | None = None
        marker: str = ""
        for child in children[2:]:
            if isinstance(child, Token):
                marker: str = child.type
            elif isinstance(child, list):
                members: list[Node] | None = [
                    item for item in child if isinstance(item, Node)
                ]
            elif isinstance(child, Expression):
                if marker == "IS":
                    is_target: Expression | None = child
                else:
                    extends: Expression | None = child
        return Model(
            span=span_of(meta),
            name=children[1].value,
            template_parameters=template_of(children),
            extends=extends,
            is_target=is_target,
            members=members,
        )

    def model_body(self: Self, meta: Meta, children: list[Any]) -> list[Node]:
        return [child for child in children if isinstance(child, Node)]

    def model_expression(self: Self, meta: Meta, children: list[Any]) -> ModelExpression:
        return ModelExpression(span=span_of(meta), members=children[0])

    def member(self: Self, meta: Meta, children: list[Any]) -> Node:
        parts: Parts = split_annotations(children)
        node: Annotated = next(
            item for item in parts.rest if isinstance(item, Annotated)
        )
        apply_annotations(node, parts)
        return node

    def model_property(self: Self, meta: Meta, children: list[Any]) -> ModelProperty:
        expressions: list[Expression] = [
            child for child in children if isinstance(child, Expression)
        ]
        optional: bool = any(
            isinstance(child, Token) and child.type == "QMARK" for child in children
        )
        default: Expression | None = expressions[1] if len(expressions) > 1 else None
        return ModelProperty(
            span=span_of(meta),
            name=children[0],
            optional=optional,
            type_expression=expressions[0],
            default=default,
        )

    def spread(self: Self, meta: Meta, children: list[Any]) -> Spread:
        return Spread(span=span_of(meta), reference=children[1])

    def scalar_decl(self: Self, meta: Meta, children: list[Any]) -> Scalar:
        extends: Reference | None = None
        for child in children:
            if isinstance(child, Reference):
                extends: Reference | None = child
        return Scalar(
            span=span_of(meta),
            name=children[1].value,
            template_parameters=template_of(children),
            extends=extends,
        )

    def enum_decl(self: Self, meta: Meta, children: list[Any]) -> Enum:
        return Enum(
            span=span_of(meta),
            name=children[1].value,
            members=[child for child in children[2:] if isinstance(child, Node)],
        )

    def enum_member(self: Self, meta: Meta, children: list[Any]) -> Node:
        parts: Parts = split_annotations(children)
        spreads: list[Spread] = [
            item for item in parts.rest if isinstance(item, Spread)
        ]
        if spreads:
            apply_annotations(spreads[0], parts)
            return spreads[0]
        names: list[str] = [
            item
            for item in parts.rest
            if isinstance(item, str) and not isinstance(item, Token)
        ]
        values: list[Expression] = [
            item for item in parts.rest if isinstance(item, Expression)
        ]
        return EnumMember(
            span=span_of(meta),
            name=names[0],
            value=values[0] if values else None,
            docs=parts.docs,
            decorators=parts.decorators,
            directives=parts.directives,
        )

    def enum_value(self: Self, meta: Meta, children: list[Any]) -> Expression:
        return literal_of(span_of(meta), children[0])

    def union_decl(self: Self, meta: Meta, children: list[Any]) -> Union:
        extends: Expression | None = None
        variants: list[UnionVariant] = []
        for child in children[2:]:
            if isinstance(child, UnionVariant):
                variants.append(child)
            elif isinstance(child, Expression):
                extends: Expression | None = child
        return Union(
            span=span_of(meta),
            name=children[1].value,
            template_parameters=template_of(children),
            extends=extends,
            variants=variants,
        )

    def variant(self: Self, meta: Meta, children: list[Any]) -> UnionVariant:
        parts: Parts = split_annotations(children)
        names: list[str] = [
            item
            for item in parts.rest
            if isinstance(item, str) and not isinstance(item, Token)
        ]
        values: list[Expression] = [
            item for item in parts.rest if isinstance(item, Expression)
        ]
        name: str | None = names[0] if names else None
        return UnionVariant(
            span=span_of(meta),
            name=name,
            value=values[0],
            docs=parts.docs,
            decorators=parts.decorators,
            directives=parts.directives,
        )

    def interface_decl(self: Self, meta: Meta, children: list[Any]) -> Interface:
        extends: list[Reference] = []
        operations: list[Operation] = []
        for child in children[2:]:
            if isinstance(child, Reference):
                extends.append(child)
            elif isinstance(child, Operation):
                operations.append(child)
        return Interface(
            span=span_of(meta),
            name=children[1].value,
            template_parameters=template_of(children),
            extends=extends,
            operations=operations,
        )

    def operation_member(self: Self, meta: Meta, children: list[Any]) -> Operation:
        parts: Parts = split_annotations(children)
        operation: Operation = operation_of(span_of(meta), parts.rest)
        apply_annotations(operation, parts)
        return operation

    def operation_decl(self: Self, meta: Meta, children: list[Any]) -> Operation:
        return operation_of(span_of(meta), children)

    def signature(self: Self, meta: Meta, children: list[Any]) -> Signature:
        return Signature(
            span=span_of(meta),
            parameters=[child for child in children if isinstance(child, Parameter)],
            return_type=children[-1],
        )

    def parameter(self: Self, meta: Meta, children: list[Any]) -> Parameter:
        optional: bool = any(
            isinstance(child, Token) and child.type == "QMARK" for child in children
        )
        return Parameter(
            span=span_of(meta),
            name=children[0].value,
            optional=optional,
            type_expression=children[-1],
        )

    def alias_decl(self: Self, meta: Meta, children: list[Any]) -> Alias:
        return Alias(
            span=span_of(meta),
            name=children[1].value,
            template_parameters=template_of(children),
            value=children[-2],
        )

    def template_params(
        self: Self, meta: Meta, children: list[Any]
    ) -> tuple[TemplateParameter, ...]:
        return tuple(
            child for child in children if isinstance(child, TemplateParameter)
        )

    def template_param(self: Self, meta: Meta, children: list[Any]) -> TemplateParameter:
        constraint: Expression | None = None
        default: Expression | None = None
        marker: str = ""
        for child in children[1:]:
            if isinstance(child, Token):
                marker: str = child.type
            elif isinstance(child, Expression):
                if marker == "EXTENDS":
                    constraint: Expression | None = child
                else:
                    default: Expression | None = child
        return TemplateParameter(
            span=span_of(meta),
            name=children[0].value,
            constraint=constraint,
            default=default,
        )

    def reference(self: Self, meta: Meta, children: list[Any]) -> Reference:
        return Reference(
            span=span_of(meta),
            names=children[0],
            arguments=[
                child
                for child in children[1:]
                if isinstance(child, (Expression, NamedArgument))
            ],
        )

    def named_argument(self: Self, meta: Meta, children: list[Any]) -> NamedArgument:
        return NamedArgument(
            span=span_of(meta),
            name=children[0].value,
            value=children[-1],
        )

    def dotted(self: Self, meta: Meta, children: list[Any]) -> tuple[str, ...]:
        return tuple(
            str(child.value)
            for child in children
            if isinstance(child, Token) and child.type == "NAME"
        )

    def name(self: Self, meta: Meta, children: list[Any]) -> str:
        return str(children[0].value)

    def literal(self: Self, meta: Meta, children: list[Any]) -> Expression:
        return literal_of(span_of(meta), children[0])

    def builtin(self: Self, meta: Meta, children: list[Any]) -> BuiltinType:
        return BuiltinType(span=span_of(meta), name=children[0].type.lower())

    def union_type(self: Self, meta: Meta, children: list[Any]) -> UnionType:
        return UnionType(
            span=span_of(meta),
            members=[child for child in children if isinstance(child, Expression)],
        )

    def intersect(self: Self, meta: Meta, children: list[Any]) -> IntersectionType:
        return IntersectionType(
            span=span_of(meta),
            members=[child for child in children if isinstance(child, Expression)],
        )

    def array_type(self: Self, meta: Meta, children: list[Any]) -> ArrayType:
        return ArrayType(
            span=span_of(meta),
            element=children[0],
            dimensions=len(children) - 1,
        )

    def tuple_type(self: Self, meta: Meta, children: list[Any]) -> TupleType:
        return TupleType(
            span=span_of(meta),
            items=[child for child in children if isinstance(child, Expression)],
        )

    def paren_type(self: Self, meta: Meta, children: list[Any]) -> ParenType:
        return ParenType(span=span_of(meta), inner=children[1])


def build(tree: Tree[Token]) -> File:
    result: object = Build().transform(tree)
    assert isinstance(result, File)
    return result
