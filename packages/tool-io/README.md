[typespec]: https://typespec.io/
[typespec-python-models]: ../typespec-python-models/README.md

# `tool-io`

[`tool-io`](./.) is a Python library that defines MCP tooling integration and built-in tools.

```mermaid
flowchart BT
  sandbox["sandbox"]
  subgraph commands_pkg["commands"]
    cmd["Cat, Chmod, Cp, Grep, Ls, Mv, Rg and Stat<br/>parse, check and start"]
  end
  subgraph shell_lang_pkg["shell-lang"]
    registry["COMMANDS<br/>name to class"]
    interpreter["parse and run<br/>refuses unknown or invalid commands"]
  end
  subgraph tool_io_pkg["tool-io"]
    terminal["Terminal<br/>one Runtime across calls<br/>errors as ShellError and TimedOut"]
    editor["Editor"]
  end
  sandbox --> cmd
  sandbox --> interpreter
  sandbox --> terminal
  sandbox --> editor
  cmd -- "classes" --> registry
  registry --> interpreter
  interpreter --> terminal
```

## Development

### Build

```sh
$ nix develop
$ uv build --package tool-io
```

### Test

```sh
$ nix develop
$ uv run --package tool-io pytest packages/tool-io
```

### Lint

```sh
$ nix develop
$ ruff check packages/tool-io
```

### Format

```sh
$ nix develop
$ ruff format packages/tool-io
```

#### Rebuild TypeSpec [`dist/`](../typespec-python-models/dist/)

```sh
$ nix develop
$ npm --prefix packages/typespec-python-models run build
```

#### Generate Classes from TypeSpec

The classes in [`src/tool_io/spec/`](./src/tool_io/spec/) are generated from the [TypeSpec][typespec] definitions in [`spec/`](./spec/) by the [`typespec-python-models`][typespec-python-models] TypeScript emitter. Generated Python code is emitted under [`src/tool_io/spec/`](./src/tool_io/spec/)

```sh
$ nix run .#tool-io-types
```
