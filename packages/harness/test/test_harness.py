import json
import tempfile
from collections.abc import Callable, Generator
from contextlib import contextmanager
from importlib import import_module
from inspect import isabstract
from pathlib import Path
from pkgutil import iter_modules
from typing import Any, cast

import tool_io.tools as implementations
from anthropic.types import (
    ContentBlock,
    Message,
    TextBlock,
    ToolResultBlockParam,
    ToolUseBlock,
    Usage,
)
from harness import Harness
from hypothesis import given
from hypothesis import strategies as st
from sandbox import Access, DirectoryEntry, Sandbox
from tool_io.spec.errors import InvalidInput
from tool_io.spec.runtime.tool import Tool
from tool_io.spec.tool import Tools

type Call = tuple[str, dict[str, object], bool]

for module in iter_modules(implementations.__path__, f"{implementations.__name__}."):
    import_module(module.name)

SCHEMAS: dict[str, dict[str, Any]] = {
    schema["name"]: schema["input_schema"]
    for tool in Tools
    for schema in tool.value.message_schema()
}
RETYPED: dict[str, object] = {
    "string": 1,
    "integer": True,
    "boolean": 1,
    "array": "a",
    "object": 1,
}
STRINGS: st.SearchStrategy[str] = st.sampled_from(["", "a", "b", "ab", "*"])
UNKNOWN: st.SearchStrategy[Call] = (
    st.text(max_size=5)
    .filter(lambda name: name not in SCHEMAS)
    .map(lambda name: (name, {}, False))
)


def values(schema: dict[str, Any]) -> st.SearchStrategy[object]:
    match schema["type"]:
        case "string":
            return STRINGS
        case "integer":
            return st.integers(1, 3)
        case "boolean":
            return st.booleans()
        case "array":
            return st.lists(values(schema["items"]), max_size=3)
        case "object":
            return objects(schema)
        case kind:
            raise NotImplementedError(kind)


def objects(schema: dict[str, Any]) -> st.SearchStrategy[dict[str, object]]:
    required: list[str] = [str(name) for name in schema["required"]]

    return st.fixed_dictionaries(
        {name: values(schema["properties"][name]) for name in required},
        optional={
            name: values(member)
            for name, member in schema["properties"].items()
            if name not in required
        },
    )


@st.composite
def calls(draw: st.DrawFn) -> Call:
    name: str = draw(st.sampled_from(sorted(SCHEMAS)))
    schema: dict[str, Any] = SCHEMAS[name]
    data: dict[str, object] = draw(objects(schema))

    match draw(st.sampled_from(["valid", "missing", "extra", "retyped"])):
        case "missing":
            dropped: str = draw(
                st.sampled_from([str(name) for name in schema["required"]])
            )

            return (
                name,
                {key: value for key, value in data.items() if key != dropped},
                False,
            )
        case "extra":
            return name, {**data, "unknown": None}, False
        case "retyped":
            changed: str = draw(st.sampled_from(sorted(data)))
            kind: str = str(schema["properties"][changed]["type"])

            return name, {**data, changed: RETYPED[kind]}, False
        case _:
            return name, data, True


@contextmanager
def harnesses() -> Generator[Harness]:
    with tempfile.TemporaryDirectory() as directory:
        sandbox: Sandbox = Sandbox(
            root=Path(directory),
            entries=[DirectoryEntry(path=Path(), access=Access.WRITE)],
        )

        tools: list[Tool[Any, Any]] = []

        for spec in Tools:
            concrete: type[Tool[Any, Any]] = next(
                sub for sub in spec.value.__subclasses__() if not isabstract(sub)
            )
            tools.append(cast(Callable[[Sandbox], Tool[Any, Any]], concrete)(sandbox))

        yield Harness(tools=tools)


@given(calls())
def test_call_rejects_exactly_what_the_schema_rejects(call: Call) -> None:
    name, data, valid = call

    with harnesses() as harness:
        try:
            harness.ops[name].call(name=name, data=data)
            rejected: bool = False
        except InvalidInput:
            rejected: bool = True
        except harness.errors:
            rejected: bool = False

    assert rejected != valid


@given(st.lists(st.tuples(st.booleans(), st.one_of(calls(), UNKNOWN))))
def test_handle_message_answers_every_call_in_order(
    items: list[tuple[bool, Call]],
) -> None:
    blocks: list[ContentBlock] = []
    uses: list[tuple[ToolUseBlock, bool]] = []

    for index, (prefaced, (name, data, valid)) in enumerate(items):
        use: ToolUseBlock = ToolUseBlock(
            id=str(index), input=data, name=name, type="tool_use"
        )

        if prefaced:
            blocks.append(TextBlock(text="text", type="text"))

        blocks.append(use)
        uses.append((use, valid))

    message: Message = Message(
        id="message",
        content=blocks,
        model="model",
        role="assistant",
        type="message",
        usage=Usage(input_tokens=0, output_tokens=0),
    )

    with harnesses() as harness:
        results: list[ToolResultBlockParam] = harness.handle_message(message)

    assert [result["tool_use_id"] for result in results] == [
        use.id for use, valid in uses
    ]

    for (use, valid), result in zip(uses, results, strict=True):
        content: object = result.get("content")
        failed: bool = result.get("is_error", False)

        assert isinstance(content, str)

        if use.name not in SCHEMAS:
            assert failed
            assert content == f"{use.name} is not a tool"
        elif not valid:
            assert failed
        elif not failed:
            assert isinstance(json.loads(content), dict)
