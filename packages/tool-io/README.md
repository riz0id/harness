# `tool-io`

The `tool-io` package manages MCP tool calls made by a model.

## Development

### Build

```sh
$ nix develop
$ uv build --package model-io
```

#### Rebuild TypeSpec `dist/`

```sh
nix develop --command npm --prefix packages/typespec-python-models run build
```

#### Generate Classes from TypeSpec

```sh
$ nix run .#tool-io-types
```
