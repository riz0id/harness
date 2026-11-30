[typespec]: https://typespec.io/
[typespec-python-models]: ../typespec-python-models/README.md

# [`sandbox`](./.)

[`sandbox`](./.) is a Python library that is used to implement dynamic sandboxing of agents.

## Development

### Build

```sh
$ nix develop
$ uv build --package sandbox
```

### Test

```sh
$ nix develop
$ uv run --package sandbox pytest packages/sandbox
```

### Lint

```sh
$ nix develop
$ ruff check packages/sandbox
```

### Format

```sh
$ nix develop
$ ruff format packages/sandbox
```

#### Rebuild TypeSpec [`dist/`](../typespec-python-models/dist/)

```sh
$ nix develop
$ npm --prefix packages/typespec-python-models run build
```

#### Generate Classes from TypeSpec

The classes in [`src/sandbox/spec/`](./src/sandbox/spec/) are generated from the [TypeSpec][typespec] definitions in [`spec/`](./spec/) by the [`typespec-python-models`][typespec-python-models] TypeScript emitter. Generated Python code is emitted under [`src/sandbox/spec/`](./src/sandbox/spec/)

```sh
$ nix run .#sandbox-types
```
