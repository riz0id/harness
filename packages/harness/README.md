[anthropic-sdk]: https://github.com/anthropics/anthropic-sdk-python
[messages-api]: https://platform.claude.com/docs/en/api/messages
[tool-io]: ../tool-io/README.md

# `harness`

[`harness`](./.) is a Python library that connects tools to the [Messages API][messages-api] for the LLM harness. It provides the tool definitions for a request from [`tool-io`][tool-io], and it turns each tool call in a reply into a tool result. It uses the types of the [Anthropic Python SDK][anthropic-sdk].

## Development

### Build

```sh
$ nix develop
$ uv build --package harness
```

### Test

```sh
$ nix develop
$ uv run --package harness pytest packages/harness
```

### Lint

```sh
$ nix develop
$ ruff check packages/harness
```

### Format

```sh
$ nix develop
$ ruff format packages/harness
```
