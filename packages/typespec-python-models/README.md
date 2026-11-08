# `typespec-python-models`

A [`TypeSpec` emitter][typespec] that emits Python [`dataclasses`](https://docs.python.org/3/library/dataclasses.html) from [`TypeSpec` specifications][typespec].

## Usage

```sh
$ nix develop
$ packages/typespec-python-models/node_modules/.bin/tsp compile main.tsp --emit ./packages/typespec-python-models --option typespec-python-models.output-file=models.py
```

## Development

### Build

```sh
$ nix develop
$ npm install --prefix packages/typespec-python-models
$ npm run build --prefix packages/typespec-python-models
```

[typespec]: https://typespec.io/
