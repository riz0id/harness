[typespec]: https://typespec.io/
[typespec-python-cli]: ../typespec-python-cli/README.md
[typespec-python-models]: ../typespec-python-models/README.md

# `typespec-python`

[`typespec-python`](./.) is a library of [`TypeSpec`][typespec] helpers shared by the [`typespec-python-models`][typespec-python-models] and [`typespec-python-cli`][typespec-python-cli] emitters. It provides Python text and import rendering, module output paths, enum and field rendering, and the decorator state both emitters read. It is not an emitter itself.

## Development

### Build

```sh
$ nix develop
$ npm install
$ npm run build --prefix packages/typespec-python
```

### Test

This package has no tests.

### Lint

```sh
$ nix develop
$ biome check packages/typespec-python
```

### Format

```sh
$ nix develop
$ biome check --write packages/typespec-python
```
