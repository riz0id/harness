# `tool-io`

The `tool-io` package defines the file tools a model can call (read, update, write and search) and runs them inside a `sandbox`.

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
