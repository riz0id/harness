# `model-io`

`model-io` is a Python library that handles a single streaming exchange with the [Messages API][messages-api] for the LLM harness. It is built on the [Anthropic Python SDK][anthropic-sdk].

## Development

### Build

```sh
$ nix develop
$ uv build --package model-io
```

#### Generate Classes from TypeSpec

```sh
$ nix run .#model-io-types
```

[messages-api]: https://platform.claude.com/docs/en/api/messages
[anthropic-sdk]: https://github.com/anthropics/anthropic-sdk-python
