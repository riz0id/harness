# `tool-io`

The `tool-io` package defines MCP tooling integration and built-in tools.

## Development

### Build

```sh
$ nix develop
$ uv build --package tool-io
```

#### Rebuild TypeSpec `dist/`

```sh
nix develop --command npm --prefix packages/typespec-python-models run build
```

#### Generate Classes from TypeSpec

```sh
$ nix run .#tool-io-types
```
