[commands]: packages/commands/README.md
[harness]: packages/harness/README.md
[model-io]: packages/model-io/README.md
[sandbox]: packages/sandbox/README.md
[shell-lang]: packages/shell-lang/README.md
[tool-io]: packages/tool-io/README.md
[typespec-python]: packages/typespec-python/README.md
[typespec-python-cli]: packages/typespec-python-cli/README.md
[typespec-python-models]: packages/typespec-python-models/README.md

# `llm-harness`

An LLM agent harness in Python.

## Packages

- [`commands`][commands]: command line grammars, generated from TypeSpec by [`typespec-python-cli`][typespec-python-cli].
- [`harness`][harness]: the LLM agent, built on [`model-io`][model-io], [`sandbox`][sandbox] and [`tool-io`][tool-io].
- [`model-io`][model-io]: a single streaming exchange with the Messages API.
- [`sandbox`][sandbox]: dynamic sandboxing of agent filesystem access.
- [`shell-lang`][shell-lang]: a parser and interpreter for a subset of the shell language, which runs the commands in [`commands`][commands] in a sandbox.
- [`tool-io`][tool-io]: management of MCP tool calls made by a model.
- [`typespec-python`][typespec-python]: shared TypeSpec helpers for the Python emitters.
- [`typespec-python-cli`][typespec-python-cli]: a TypeSpec emitter for flat command line grammars.
- [`typespec-python-models`][typespec-python-models]: a TypeSpec emitter for Python dataclasses.

Solid arrows are package dependencies, and dashed arrows are code generation. Each arrow points from what is used to what uses it.

```mermaid
flowchart BT
  subgraph python["Python packages"]
    model_io["model-io"]
    sandbox["sandbox"]
    subgraph tools["Tools"]
      tool_io["tool-io"]
      commands["commands"]
      shell_lang["shell-lang"]
    end
    harness["harness"]
  end
  subgraph typespec["TypeSpec emitters"]
    typespec_python["typespec-python"]
    typespec_python_models["typespec-python-models"]
    typespec_python_cli["typespec-python-cli"]
  end
  model_io --> harness
  sandbox --> tool_io
  sandbox --> commands
  sandbox --> shell_lang
  sandbox --> harness
  commands --> shell_lang
  shell_lang --> tool_io
  tool_io --> harness
  typespec_python --> typespec_python_models
  typespec_python --> typespec_python_cli
  typespec_python_models -.->|generates| sandbox
  typespec_python_models -.->|generates| tool_io
  typespec_python_cli -.->|generates| commands
```

## Development

### Documentation

```sh
$ uv sync --all-packages
$ uv run --group docs sphinx-build -b html docs docs/_build/html
```

### Generate Python from TypeSpec

To run all TypeSpec → Python code generation, use the command:

```sh
$ nix run .#types
```

### IDE

```sh
$ nix develop
$ npm install
$ code .
```
