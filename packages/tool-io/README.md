# `tool-io`

The `tool-io` package manages MCP tool calls made by a model.

## Development

### Build

```sh
$ nix develop
$ uv build --package model-io
```

#### Generate Classes from TypeSpec

```sh
$ nix run .#tool-io-types
```
