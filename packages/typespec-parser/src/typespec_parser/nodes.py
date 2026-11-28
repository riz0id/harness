from dataclasses import dataclass, field

__all__ = [
    "Alias",
    "Annotated",
    "ArrayType",
    "AugmentDecorator",
    "BooleanLiteral",
    "BuiltinType",
    "Decorator",
    "Directive",
    "Enum",
    "EnumMember",
    "Expression",
    "File",
    "Import",
    "Interface",
    "IntersectionType",
    "Model",
    "ModelExpression",
    "ModelProperty",
    "Namespace",
    "NamedArgument",
    "Node",
    "NumericLiteral",
    "Operation",
    "Parameter",
    "ParenType",
    "Reference",
    "Scalar",
    "Signature",
    "Span",
    "Spread",
    "StringLiteral",
    "TemplateParameter",
    "TupleType",
    "Union",
    "UnionType",
    "UnionVariant",
    "Using",
]


@dataclass(kw_only=True)
class Span:
    start_line: int
    start_column: int
    end_line: int
    end_column: int


@dataclass(kw_only=True)
class Node:
    span: Span


@dataclass(kw_only=True)
class Directive(Node):
    name: str
    arguments: list[str]


@dataclass(kw_only=True)
class Decorator(Node):
    names: tuple[str, ...]
    arguments: list[Expression]


@dataclass(kw_only=True)
class Annotated(Node):
    docs: list[str] = field(default_factory=list)
    decorators: list[Decorator] = field(default_factory=list)
    directives: list[Directive] = field(default_factory=list)


@dataclass(kw_only=True)
class File(Node):
    items: list[Node]


@dataclass(kw_only=True)
class Import(Node):
    path: str


@dataclass(kw_only=True)
class Using(Node):
    names: tuple[str, ...]


@dataclass(kw_only=True)
class AugmentDecorator(Node):
    names: tuple[str, ...]
    arguments: list[Expression]


@dataclass(kw_only=True)
class Namespace(Annotated):
    names: tuple[str, ...]
    items: list[Node] | None


@dataclass(kw_only=True)
class Model(Annotated):
    name: str
    template_parameters: list[TemplateParameter]
    extends: Expression | None
    is_target: Expression | None
    members: list[Node] | None


@dataclass(kw_only=True)
class ModelProperty(Annotated):
    name: str
    optional: bool
    type_expression: Expression
    default: Expression | None


@dataclass(kw_only=True)
class Spread(Annotated):
    reference: Reference


@dataclass(kw_only=True)
class Scalar(Annotated):
    name: str
    template_parameters: list[TemplateParameter]
    extends: Reference | None


@dataclass(kw_only=True)
class Enum(Annotated):
    name: str
    members: list[Node]


@dataclass(kw_only=True)
class EnumMember(Annotated):
    name: str
    value: Expression | None


@dataclass(kw_only=True)
class Union(Annotated):
    name: str
    template_parameters: list[TemplateParameter]
    extends: Expression | None
    variants: list[UnionVariant]


@dataclass(kw_only=True)
class UnionVariant(Annotated):
    name: str | None
    value: Expression


@dataclass(kw_only=True)
class Interface(Annotated):
    name: str
    template_parameters: list[TemplateParameter]
    extends: list[Reference]
    operations: list[Operation]


@dataclass(kw_only=True)
class Operation(Annotated):
    name: str
    template_parameters: list[TemplateParameter]
    parameters: list[Parameter]
    return_type: Expression | None
    is_target: Reference | None


@dataclass(kw_only=True)
class Alias(Annotated):
    name: str
    template_parameters: list[TemplateParameter]
    value: Expression


@dataclass(kw_only=True)
class Signature(Node):
    parameters: list[Parameter]
    return_type: Expression


@dataclass(kw_only=True)
class Parameter(Node):
    name: str
    optional: bool
    type_expression: Expression


@dataclass(kw_only=True)
class TemplateParameter(Node):
    name: str
    constraint: Expression | None
    default: Expression | None


@dataclass(kw_only=True)
class NamedArgument(Node):
    name: str
    value: Expression


@dataclass(kw_only=True)
class Expression(Node):
    pass


@dataclass(kw_only=True)
class Reference(Expression):
    names: tuple[str, ...]
    arguments: list[Expression | NamedArgument]


@dataclass(kw_only=True)
class StringLiteral(Expression):
    value: str


@dataclass(kw_only=True)
class NumericLiteral(Expression):
    raw: str


@dataclass(kw_only=True)
class BooleanLiteral(Expression):
    value: bool


@dataclass(kw_only=True)
class BuiltinType(Expression):
    name: str


@dataclass(kw_only=True)
class UnionType(Expression):
    members: list[Expression]


@dataclass(kw_only=True)
class IntersectionType(Expression):
    members: list[Expression]


@dataclass(kw_only=True)
class ArrayType(Expression):
    element: Expression
    dimensions: int


@dataclass(kw_only=True)
class TupleType(Expression):
    items: list[Expression]


@dataclass(kw_only=True)
class ParenType(Expression):
    inner: Expression


@dataclass(kw_only=True)
class ModelExpression(Expression):
    members: list[Node]
