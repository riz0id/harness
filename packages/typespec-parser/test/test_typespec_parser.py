import pytest
from hypothesis import given
from hypothesis import strategies as st

from typespec_parser import ParseError, parse
from typespec_parser.lexer import KEYWORDS
from typespec_parser.nodes import (
    Alias,
    ArrayType,
    AugmentDecorator,
    BooleanLiteral,
    BuiltinType,
    Decorator,
    Enum,
    EnumMember,
    Import,
    Interface,
    IntersectionType,
    Model,
    ModelProperty,
    Namespace,
    NamedArgument,
    Node,
    NumericLiteral,
    Operation,
    ParenType,
    Reference,
    Scalar,
    Spread,
    StringLiteral,
    TemplateParameter,
    TupleType,
    Union,
    UnionType,
    UnionVariant,
    Using,
)

ENCODINGS: dict[str, str] = {
    "\r": "\\r",
    "\n": "\\n",
    "\t": "\\t",
    '"': '\\"',
    "\\": "\\\\",
    "$": "\\$",
    "@": "\\@",
    "`": "\\`",
}

KEYWORD_NAMES: list[str] = sorted(KEYWORDS)
IDENTIFIERS: st.SearchStrategy[str] = st.from_regex(
    r"[A-Za-z][A-Za-z0-9]{0,10}", fullmatch=True
).filter(lambda word: word not in KEYWORDS)
TEXT: st.SearchStrategy[str] = st.text(
    alphabet=st.characters(exclude_characters='"\\\r\n', exclude_categories=("Cs",))
)
ESCAPABLE_TEXT: st.SearchStrategy[str] = st.text(alphabet='\r\n\t"\\$@`abcxyz ')
DOC_TEXT: st.SearchStrategy[str] = st.text(
    alphabet=st.characters(exclude_categories=("Cs",))
).filter(lambda text: "*/" not in text and not text.startswith(("*", "/")))
NON_NEGATIVE: st.SearchStrategy[int] = st.integers(min_value=0)


def encode(text: str) -> str:
    return "".join(ENCODINGS.get(character, character) for character in text)


def only_item(source: str) -> Node:
    items: list[Node] = parse(source).items
    assert len(items) == 1
    return items[0]


def names_of(node: Node) -> tuple[str, ...]:
    assert isinstance(node, Reference)
    return node.names


@given(
    st.lists(st.tuples(IDENTIFIERS, st.booleans()), min_size=1, max_size=5, unique_by=lambda pair: pair[0])
)
def test_model_properties_keep_names_and_optionality(
    properties: list[tuple[str, bool]],
) -> None:
    body: str = " ".join(
        f"{name}{'?' if optional else ''}: string;" for name, optional in properties
    )
    node: Node = only_item(f"model M {{ {body} }}")
    assert isinstance(node, Model)
    found: list[tuple[str, bool]] = []
    for member in node.members or []:
        assert isinstance(member, ModelProperty)
        found.append((member.name, member.optional))
    assert found == properties


@given(
    st.lists(
        st.tuples(IDENTIFIERS, st.sampled_from([";", ","])),
        min_size=1,
        max_size=5,
        unique_by=lambda pair: pair[0],
    )
)
def test_model_members_accept_either_separator(members: list[tuple[str, str]]) -> None:
    body: str = " ".join(
        f"{name}: string{separator}" for name, separator in members
    )
    node: Node = only_item(f"model M {{ {body} }}")
    assert isinstance(node, Model)
    assert len(node.members or []) == len(members)


@given(IDENTIFIERS, TEXT)
def test_model_default_value_is_a_string_literal(name: str, text: str) -> None:
    node: Node = only_item(f'model M {{ {name}: string = "{text}"; }}')
    assert isinstance(node, Model)
    member: Node = (node.members or [])[0]
    assert isinstance(member, ModelProperty)
    assert isinstance(member.default, StringLiteral)
    assert member.default.value == text


@given(IDENTIFIERS, IDENTIFIERS)
def test_model_extends_names_its_base(name: str, base: str) -> None:
    node: Node = only_item(f"model {name} extends {base} {{}}")
    assert isinstance(node, Model)
    assert node.extends is not None
    assert names_of(node.extends) == (base,)
    assert node.members == []


@given(IDENTIFIERS, IDENTIFIERS)
def test_model_is_form_without_body(name: str, target: str) -> None:
    node: Node = only_item(f"model {name} is {target};")
    assert isinstance(node, Model)
    assert node.is_target is not None
    assert names_of(node.is_target) == (target,)
    assert node.members is None


@given(IDENTIFIERS, IDENTIFIERS, IDENTIFIERS)
def test_model_is_form_with_body(name: str, target: str, prop: str) -> None:
    node: Node = only_item(f"model {name} is {target} {{ {prop}: string; }}")
    assert isinstance(node, Model)
    assert node.is_target is not None
    assert names_of(node.is_target) == (target,)
    assert len(node.members or []) == 1


@given(IDENTIFIERS, IDENTIFIERS)
def test_model_spread_names_its_source(name: str, source: str) -> None:
    node: Node = only_item(f"model {name} {{ ...{source}; }}")
    assert isinstance(node, Model)
    member: Node = (node.members or [])[0]
    assert isinstance(member, Spread)
    assert names_of(member.reference) == (source,)


@given(st.lists(IDENTIFIERS, min_size=1, max_size=4, unique=True))
def test_model_template_parameters_without_constraints(params: list[str]) -> None:
    node: Node = only_item(f"model M<{', '.join(params)}> {{}}")
    assert isinstance(node, Model)
    assert [parameter.name for parameter in node.template_parameters] == params
    assert all(
        parameter.constraint is None and parameter.default is None
        for parameter in node.template_parameters
    )


@given(IDENTIFIERS, IDENTIFIERS, IDENTIFIERS)
def test_model_template_constraint_and_default(
    parameter: str, constraint: str, default: str
) -> None:
    node: Node = only_item(f"model M<{parameter} extends {constraint} = {default}> {{}}")
    assert isinstance(node, Model)
    template: TemplateParameter = node.template_parameters[0]
    assert template.constraint is not None
    assert names_of(template.constraint) == (constraint,)
    assert template.default is not None
    assert names_of(template.default) == (default,)


@given(DOC_TEXT)
def test_doc_comment_attaches_to_declaration(text: str) -> None:
    node: Node = only_item(f"/**{text}*/ model M {{}}")
    assert isinstance(node, Model)
    assert node.docs == [text]


@given(DOC_TEXT, IDENTIFIERS)
def test_doc_comment_attaches_to_model_property(text: str, name: str) -> None:
    node: Node = only_item(f"model M {{ /**{text}*/ {name}: string; }}")
    assert isinstance(node, Model)
    member: Node = (node.members or [])[0]
    assert isinstance(member, ModelProperty)
    assert member.docs == [text]


@given(IDENTIFIERS, st.lists(ESCAPABLE_TEXT, max_size=3))
def test_decorator_arguments_keep_their_values(name: str, texts: list[str]) -> None:
    arguments: str = ", ".join(f'"{encode(text)}"' for text in texts)
    node: Node = only_item(f"@{name}({arguments}) model M {{}}")
    assert isinstance(node, Model)
    assert len(node.decorators) == 1
    decorator: Decorator = node.decorators[0]
    assert decorator.names == (name,)
    values: list[str] = []
    for argument in decorator.arguments:
        assert isinstance(argument, StringLiteral)
        values.append(argument.value)
    assert values == texts


@given(IDENTIFIERS, IDENTIFIERS)
def test_decorator_name_may_be_dotted(first: str, second: str) -> None:
    node: Node = only_item(f"@{first}.{second}() model M {{}}")
    assert isinstance(node, Model)
    assert node.decorators[0].names == (first, second)
    assert node.decorators[0].arguments == []


@given(st.sampled_from(["deprecated", "suppress"]), st.lists(TEXT, max_size=2))
def test_directive_arguments_are_kept(name: str, arguments: list[str]) -> None:
    quoted: str = "".join(f' "{argument}"' for argument in arguments)
    node: Node = only_item(f"#{name}{quoted}\nmodel M {{}}")
    assert isinstance(node, Model)
    assert [directive.name for directive in node.directives] == [name]
    assert node.directives[0].arguments == arguments


@given(IDENTIFIERS, IDENTIFIERS, st.lists(TEXT, max_size=2))
def test_augment_decorator_names_its_target(
    name: str, target: str, texts: list[str]
) -> None:
    extra: str = "".join(f', "{text}"' for text in texts)
    node: Node = only_item(f"@@{name}({target}{extra});")
    assert isinstance(node, AugmentDecorator)
    assert node.names == (name,)
    assert len(node.arguments) == len(texts) + 1
    assert names_of(node.arguments[0]) == (target,)


@given(IDENTIFIERS, IDENTIFIERS)
def test_scalar_extends_names_its_base(name: str, base: str) -> None:
    node: Node = only_item(f"scalar {name} extends {base};")
    assert isinstance(node, Scalar)
    assert node.extends is not None
    assert names_of(node.extends) == (base,)
    assert node.template_parameters == []


@given(IDENTIFIERS, st.lists(IDENTIFIERS, min_size=1, max_size=3, unique=True))
def test_scalar_template_parameters(name: str, params: list[str]) -> None:
    node: Node = only_item(f"scalar {name}<{', '.join(params)}>;")
    assert isinstance(node, Scalar)
    assert [parameter.name for parameter in node.template_parameters] == params


@given(
    st.lists(
        st.tuples(
            IDENTIFIERS,
            st.one_of(st.none(), TEXT, NON_NEGATIVE),
        ),
        min_size=1,
        max_size=5,
        unique_by=lambda pair: pair[0],
    )
)
def test_enum_members_keep_names_and_values(
    members: list[tuple[str, str | int | None]],
) -> None:
    parts: list[str] = []
    for name, value in members:
        if value is None:
            parts.append(name)
        elif isinstance(value, str):
            parts.append(f'{name}: "{value}"')
        else:
            parts.append(f"{name}: {value}")
    node: Node = only_item("enum E { " + ", ".join(parts) + " }")
    assert isinstance(node, Enum)
    assert len(node.members) == len(members)
    for member, (name, value) in zip(node.members, members, strict=True):
        assert isinstance(member, EnumMember)
        assert member.name == name
        if value is None:
            assert member.value is None
        elif isinstance(value, str):
            assert isinstance(member.value, StringLiteral)
            assert member.value.value == value
        else:
            assert isinstance(member.value, NumericLiteral)
            assert member.value.raw == str(value)


@given(IDENTIFIERS, IDENTIFIERS)
def test_enum_spread_and_member(spread: str, member: str) -> None:
    node: Node = only_item(f"enum E {{ ...{spread}, {member} }}")
    assert isinstance(node, Enum)
    first: Node = node.members[0]
    second: Node = node.members[1]
    assert isinstance(first, Spread)
    assert names_of(first.reference) == (spread,)
    assert isinstance(second, EnumMember)
    assert second.name == member


@given(
    st.lists(
        st.tuples(
            st.sampled_from(["named", "quoted", "unnamed"]),
            IDENTIFIERS,
            IDENTIFIERS,
        ),
        min_size=1,
        max_size=4,
    )
)
def test_union_variant_forms(variants: list[tuple[str, str, str]]) -> None:
    parts: list[str] = []
    for kind, name, type_name in variants:
        if kind == "named":
            parts.append(f"{name}: {type_name}")
        elif kind == "quoted":
            parts.append(f'"{name}": {type_name}')
        else:
            parts.append(type_name)
    node: Node = only_item("union U { " + ", ".join(parts) + " }")
    assert isinstance(node, Union)
    assert len(node.variants) == len(variants)
    for variant, (kind, name, type_name) in zip(node.variants, variants, strict=True):
        assert isinstance(variant, UnionVariant)
        assert names_of(variant.value) == (type_name,)
        if kind == "unnamed":
            assert variant.name is None
        else:
            assert variant.name == name


@given(st.lists(IDENTIFIERS, min_size=1, max_size=3, unique=True))
def test_interface_extends_lists_bases(bases: list[str]) -> None:
    node: Node = only_item(f"interface I extends {', '.join(bases)} {{}}")
    assert isinstance(node, Interface)
    assert [names_of(base) for base in node.extends] == [(base,) for base in bases]


@given(
    st.lists(
        st.tuples(
            IDENTIFIERS,
            st.lists(IDENTIFIERS, max_size=2, unique=True),
            IDENTIFIERS,
            st.booleans(),
        ),
        min_size=1,
        max_size=3,
        unique_by=lambda operation: operation[0],
    )
)
def test_interface_operations_keep_signatures(
    operations: list[tuple[str, list[str], str, bool]],
) -> None:
    pieces: list[str] = []
    for name, params, returns, keyword in operations:
        parameters: str = ", ".join(f"{param}: string" for param in params)
        prefix: str = "op " if keyword else ""
        pieces.append(f"{prefix}{name}({parameters}): {returns};")
    node: Node = only_item("interface I { " + " ".join(pieces) + " }")
    assert isinstance(node, Interface)
    assert len(node.operations) == len(operations)
    for operation, (name, params, returns, keyword) in zip(
        node.operations, operations, strict=True
    ):
        assert operation.name == name
        assert [parameter.name for parameter in operation.parameters] == params
        assert operation.return_type is not None
        assert names_of(operation.return_type) == (returns,)


@given(
    IDENTIFIERS,
    st.lists(st.tuples(IDENTIFIERS, st.booleans()), max_size=3, unique_by=lambda pair: pair[0]),
    IDENTIFIERS,
)
def test_operation_signature(
    name: str, params: list[tuple[str, bool]], returns: str
) -> None:
    parameters: str = ", ".join(
        f"{param}{'?' if optional else ''}: string" for param, optional in params
    )
    node: Node = only_item(f"op {name}({parameters}): {returns};")
    assert isinstance(node, Operation)
    assert node.name == name
    assert [(item.name, item.optional) for item in node.parameters] == params
    assert node.return_type is not None
    assert names_of(node.return_type) == (returns,)
    assert node.is_target is None


@given(IDENTIFIERS, IDENTIFIERS)
def test_operation_is_form(name: str, target: str) -> None:
    node: Node = only_item(f"op {name} is {target};")
    assert isinstance(node, Operation)
    assert node.is_target is not None
    assert names_of(node.is_target) == (target,)
    assert node.return_type is None
    assert node.parameters == []


@given(IDENTIFIERS, IDENTIFIERS)
def test_template_operation(name: str, param: str) -> None:
    node: Node = only_item(f"op {name}<{param}>(value: {param}): {param};")
    assert isinstance(node, Operation)
    assert [template.name for template in node.template_parameters] == [param]
    assert node.return_type is not None
    assert names_of(node.return_type) == (param,)


@given(IDENTIFIERS, IDENTIFIERS, IDENTIFIERS)
def test_alias_union_value(name: str, first: str, second: str) -> None:
    node: Node = only_item(f"alias {name} = {first} | {second};")
    assert isinstance(node, Alias)
    assert isinstance(node.value, UnionType)
    assert [names_of(member) for member in node.value.members] == [
        (first,),
        (second,),
    ]


@given(IDENTIFIERS, IDENTIFIERS)
def test_template_alias_with_array(name: str, param: str) -> None:
    node: Node = only_item(f"alias {name}<{param}> = {param}[];")
    assert isinstance(node, Alias)
    assert [template.name for template in node.template_parameters] == [param]
    assert isinstance(node.value, ArrayType)
    assert node.value.dimensions == 1
    assert names_of(node.value.element) == (param,)


@given(IDENTIFIERS, st.integers(min_value=1, max_value=4))
def test_array_dimensions_count_brackets(name: str, count: int) -> None:
    node: Node = only_item(f"alias A = {name}{'[]' * count};")
    assert isinstance(node, Alias)
    assert isinstance(node.value, ArrayType)
    assert node.value.dimensions == count
    assert names_of(node.value.element) == (name,)


@given(st.lists(IDENTIFIERS, min_size=1, max_size=4))
def test_tuple_items(names: list[str]) -> None:
    node: Node = only_item(f"alias A = [{', '.join(names)}];")
    assert isinstance(node, Alias)
    assert isinstance(node.value, TupleType)
    assert [names_of(item) for item in node.value.items] == [(name,) for name in names]


@given(st.lists(IDENTIFIERS, min_size=2, max_size=4))
def test_intersection_members(names: list[str]) -> None:
    node: Node = only_item(f"alias A = {' & '.join(names)};")
    assert isinstance(node, Alias)
    assert isinstance(node.value, IntersectionType)
    assert [names_of(member) for member in node.value.members] == [
        (name,) for name in names
    ]


@given(IDENTIFIERS, IDENTIFIERS, IDENTIFIERS)
def test_intersection_binds_tighter_than_union(first: str, second: str, third: str) -> None:
    node: Node = only_item(f"alias A = {first} & {second} | {third};")
    assert isinstance(node, Alias)
    assert isinstance(node.value, UnionType)
    assert isinstance(node.value.members[0], IntersectionType)
    assert names_of(node.value.members[1]) == (third,)


@given(IDENTIFIERS, IDENTIFIERS)
def test_array_binds_tighter_than_union(first: str, second: str) -> None:
    node: Node = only_item(f"alias A = {first}[] | {second};")
    assert isinstance(node, Alias)
    assert isinstance(node.value, UnionType)
    array: Node = node.value.members[0]
    assert isinstance(array, ArrayType)
    assert array.dimensions == 1
    assert names_of(node.value.members[1]) == (second,)


@given(IDENTIFIERS, IDENTIFIERS)
def test_parenthesized_type_groups_union(first: str, second: str) -> None:
    node: Node = only_item(f"alias A = ({first} | {second})[];")
    assert isinstance(node, Alias)
    assert isinstance(node.value, ArrayType)
    assert isinstance(node.value.element, ParenType)
    assert isinstance(node.value.element.inner, UnionType)


@given(NON_NEGATIVE)
def test_decimal_literal_keeps_raw_text(number: int) -> None:
    node: Node = only_item(f"alias A = {number};")
    assert isinstance(node, Alias)
    assert isinstance(node.value, NumericLiteral)
    assert node.value.raw == str(number)


@given(NON_NEGATIVE)
def test_hexadecimal_literal_keeps_raw_text(number: int) -> None:
    node: Node = only_item(f"alias A = {hex(number)};")
    assert isinstance(node, Alias)
    assert isinstance(node.value, NumericLiteral)
    assert node.value.raw == hex(number)


@given(st.sampled_from(["true", "false"]))
def test_boolean_literal(literal: str) -> None:
    node: Node = only_item(f"alias A = {literal};")
    assert isinstance(node, Alias)
    assert isinstance(node.value, BooleanLiteral)
    assert node.value.value == (literal == "true")


@given(st.sampled_from(["void", "never", "unknown"]))
def test_builtin_types(name: str) -> None:
    node: Node = only_item(f"alias A = {name};")
    assert isinstance(node, Alias)
    assert isinstance(node.value, BuiltinType)
    assert node.value.name == name


@given(IDENTIFIERS, IDENTIFIERS, IDENTIFIERS, IDENTIFIERS)
def test_template_instance_arguments(
    generic: str, first: str, second: str, default: str
) -> None:
    node: Node = only_item(f"alias A = {generic}<{first}, {second} = {default}>;")
    assert isinstance(node, Alias)
    assert isinstance(node.value, Reference)
    assert node.value.names == (generic,)
    assert names_of(node.value.arguments[0]) == (first,)
    argument: Node = node.value.arguments[1]
    assert isinstance(argument, NamedArgument)
    assert argument.name == second
    assert names_of(argument.value) == (default,)


@given(st.lists(IDENTIFIERS, min_size=1, max_size=4))
def test_dotted_reference_keeps_segments(segments: list[str]) -> None:
    node: Node = only_item(f"alias A = {'.'.join(segments)};")
    assert isinstance(node, Alias)
    assert names_of(node.value) == tuple(segments)


@given(ESCAPABLE_TEXT)
def test_string_literal_escapes_decode(text: str) -> None:
    node: Node = only_item(f'alias A = "{encode(text)}";')
    assert isinstance(node, Alias)
    assert isinstance(node.value, StringLiteral)
    assert node.value.value == text


@given(TEXT)
def test_import_keeps_path(path: str) -> None:
    node: Node = only_item(f'import "{path}";')
    assert isinstance(node, Import)
    assert node.path == path


@given(st.lists(IDENTIFIERS, min_size=1, max_size=3))
def test_using_keeps_names(segments: list[str]) -> None:
    node: Node = only_item(f"using {'.'.join(segments)};")
    assert isinstance(node, Using)
    assert node.names == tuple(segments)


@given(st.lists(IDENTIFIERS, min_size=1, max_size=3), IDENTIFIERS)
def test_block_namespace_holds_declarations(segments: list[str], name: str) -> None:
    node: Node = only_item(f"namespace {'.'.join(segments)} {{ model {name} {{}} }}")
    assert isinstance(node, Namespace)
    assert node.names == tuple(segments)
    assert node.items is not None
    assert len(node.items) == 1
    inner: Node = node.items[0]
    assert isinstance(inner, Model)
    assert inner.name == name


@given(st.sampled_from(KEYWORD_NAMES))
def test_keyword_cannot_name_a_model_property(keyword: str) -> None:
    with pytest.raises(ParseError):
        parse(f"model M {{ {keyword}: string; }}")


@given(st.sampled_from(KEYWORD_NAMES))
def test_backticked_keyword_names_a_model_property(keyword: str) -> None:
    node: Node = only_item(f"model M {{ `{keyword}`: string; }}")
    assert isinstance(node, Model)
    member: Node = (node.members or [])[0]
    assert isinstance(member, ModelProperty)
    assert member.name == keyword


@given(IDENTIFIERS)
def test_truncated_model_is_rejected(name: str) -> None:
    source: str = f"model {name} {{ a: string }}"
    with pytest.raises(ParseError):
        parse(source[:-1])


@given(IDENTIFIERS, IDENTIFIERS, IDENTIFIERS)
def test_comma_separated_interface_members_are_rejected(
    first: str, second: str, returns: str
) -> None:
    with pytest.raises(ParseError):
        parse(f"interface I {{ {first}(): {returns}, {second}(): {returns}; }}")


@given(st.text().filter(lambda text: "*/" not in text))
def test_unterminated_comment_is_rejected(text: str) -> None:
    with pytest.raises(ParseError):
        parse("alias A = B; /*" + text)


@given(st.integers(min_value=0, max_value=5), st.sampled_from(["!", "%", "^", "~", "$"]))
def test_lexical_error_reports_its_position(lines: int, character: str) -> None:
    excinfo: pytest.ExceptionInfo[ParseError]
    with pytest.raises(ParseError) as excinfo:
        parse("\n" * lines + "model M { " + character + " }")
    assert excinfo.value.line == lines + 1
    assert excinfo.value.column == 11


@given(st.integers(min_value=0, max_value=5), IDENTIFIERS)
def test_grammar_error_reports_its_line(lines: int, name: str) -> None:
    excinfo: pytest.ExceptionInfo[ParseError]
    with pytest.raises(ParseError) as excinfo:
        parse("\n" * lines + f"model {name} {{ a string }}")
    assert excinfo.value.line == lines + 1
