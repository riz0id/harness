[typespec]: https://typespec.io/

# `typespec-python-models`

[`typespec-python-models`](./.) is a [`TypeSpec` emitter][typespec] that emits Python [`dataclasses`](https://docs.python.org/3/library/dataclasses.html) from [`TypeSpec` specifications][typespec].

## Usage

```sh
$ nix develop
$ node_modules/.bin/tsp compile main.tsp --emit ./packages/typespec-python-models
```

The output is a `spec/` Python package. The entry file becomes `spec/__init__.py`, and every other `.tsp` file becomes `spec/<path of the file from the entry file's directory, without .tsp>/__init__.py`.

## Development

### Build

```sh
$ nix develop
$ npm install
$ npm run build --prefix packages/typespec-python-models
```

### Test

This package has no tests.

### Lint

```sh
$ nix develop
$ biome check packages/typespec-python-models
```

### Format

```sh
$ nix develop
$ biome check --write packages/typespec-python-models
```
