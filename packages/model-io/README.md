[anthropic-sdk]: https://github.com/anthropics/anthropic-sdk-python
[messages-api]: https://platform.claude.com/docs/en/api/messages
[typespec]: https://typespec.io/
[typespec-python-models]: ../typespec-python-models/README.md

# `model-io`

[`model-io`](./.) is a Python library that handles a single streaming exchange with the [Messages API][messages-api] for the LLM harness. It is built on the [Anthropic Python SDK][anthropic-sdk].

## Development

### Build

```sh
$ nix develop
$ uv build --package model-io
```

### Test

```sh
$ nix develop
$ uv run --package model-io pytest packages/model-io
```

### Lint

```sh
$ nix develop
$ ruff check packages/model-io
```

### Format

```sh
$ nix develop
$ ruff format packages/model-io
```

#### Rebuild TypeSpec [`dist/`](../typespec-python-models/dist/)

```sh
$ nix develop
$ npm --prefix packages/typespec-python-models run build
```

#### Generate Classes from TypeSpec

The classes in [`src/model_io/spec/`](./src/model_io/spec/) are generated from the [TypeSpec][typespec] definitions in [`spec/`](./spec/) by the [`typespec-python-models`][typespec-python-models] TypeScript emitter. Generated Python code is emitted under [`src/model_io/spec/`](./src/model_io/spec/)

```sh
$ nix run .#model-io-types
```
