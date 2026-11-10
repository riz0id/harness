# `llm-harness`

An LLM agent harness in Python.

## Packages

- [`model-io`](packages/model-io): a single streaming exchange with the Messages API.
- [`sandbox`](packages/sandbox): dynamic sandboxing of agent filesystem access.
- [`tool-io`](packages/tool-io): management of MCP tool calls made by a model.
- [`typespec-python-models`](packages/typespec-python-models): a TypeSpec emitter for Python dataclasses.

```mermaid
flowchart BT
  sandbox["sandbox"] --> tool_io["tool-io"]
  sandbox --> model_io["model-io"]
  typespec_python_models["typespec-python-models"] --> tool_io
  typespec_python_models --> sandbox
```

## Development

### Generate Python from TypeSpec

To run all TypeSpec → Python code generation, use the command:

```sh
$ nix run .#types
```
