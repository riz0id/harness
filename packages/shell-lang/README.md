[bashlex]: https://github.com/idank/bashlex
[commands]: ../commands/README.md

# `shell-lang`

[`shell-lang`](./.) is a Python library that parses a subset of the shell language for the LLM harness: simple commands, pipelines, `&&`, `||`, `;`, and the redirections `<`, `>`, `>>` and `2>&1`. It parses the structure of a source with [`bashlex`][bashlex], keeps the quoting of each word, parses the arguments of the commands in [`commands`][commands] into their classes, and runs a parsed program in a sandbox.

## Development

### Build

```sh
$ nix develop
$ uv build --package shell-lang
```

### Test

```sh
$ nix develop
$ uv run --package shell-lang pytest packages/shell-lang
```

### Lint

```sh
$ nix develop
$ ruff check packages/shell-lang
```

### Format

```sh
$ nix develop
$ ruff format packages/shell-lang
```
