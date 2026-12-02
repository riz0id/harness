import json
import tempfile
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from anthropic.types import (
    ContentBlock,
    Message,
    TextBlock,
    ToolResultBlockParam,
    ToolUseBlock,
    Usage,
)
from harness import ERRORS, OPS, TOOLS, Harness
from hypothesis import given
from hypothesis import strategies as st
from sandbox import Access, DirectoryEntry, Sandbox
from tool_io.spec.errors import InvalidInput
from tool_io.spec.tool import Tool
from tool_io.tools.editor import Editor
from tool_io.tools.terminal import Terminal

type Call = tuple[str, dict[str, object], bool]

SCHEMAS: dict[str, dict[str, Any]] = {
    schema["name"]: schema["input_schema"]
    for tool in Tool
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
    .filter(lambda name: name not in OPS)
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
    name: str = draw(st.sampled_from(TOOLS))["name"]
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
            Path(directory), [DirectoryEntry(Path(), Access.WRITE)]
        )

        yield Harness(editor=Editor(sandbox), terminal=Terminal(sandbox))


@given(calls())
def test_dispatch_rejects_exactly_what_the_schema_rejects(call: Call) -> None:
    name, data, valid = call

    with harnesses() as harness:
        try:
            harness.dispatch_tool(op=OPS[name], data=data)
            rejected: bool = False
        except InvalidInput:
            rejected: bool = True
        except ERRORS:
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

        if use.name not in OPS:
            assert failed
            assert content == f"{use.name} is not a tool"
        elif not valid:
            assert failed
        elif not failed:
            assert isinstance(json.loads(content), dict)
