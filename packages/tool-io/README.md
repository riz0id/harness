[typespec]: https://typespec.io/
[typespec-python-models]: ../typespec-python-models/README.md

# [`tool-io`](./.)

[`tool-io`](./.) is a Python library that defines MCP tooling integration and built-in tools.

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
