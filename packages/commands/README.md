[typespec]: https://typespec.io/
[typespec-python-cli]: ../typespec-python-cli/README.md

# `commands`

[`commands`](./.) is a Python library of command line grammars for the LLM harness: `cat`, `chmod`, `cp`, `grep`, `ls`, `mv`, `rg` and `stat`. The grammars are declared in [`TypeSpec`][typespec], and the Python classes are generated from them.

## Development

### Build

```sh
$ nix develop
$ uv build --package commands
```

### Test

```sh
$ nix develop
$ uv run --package commands pytest packages/commands
```

### Lint

```sh
$ nix develop
$ ruff check packages/commands
```

### Format

```sh
$ nix develop
$ ruff format packages/commands
```

#### Rebuild TypeSpec [`dist/`](../typespec-python-cli/dist/)

```sh
$ nix develop
$ npm --prefix packages/typespec-python-cli run build
```

#### Generate Classes from TypeSpec

The classes in [`src/commands/spec/`](./src/commands/spec/) are generated from the [TypeSpec][typespec] definitions in [`spec/`](./spec/) by the [`typespec-python-cli`][typespec-python-cli] TypeScript emitter. Generated Python code is emitted under [`src/commands/spec/`](./src/commands/spec/)

```sh
$ nix run .#commands-types
```
