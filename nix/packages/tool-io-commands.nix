{
  lib,
  git,
  runCommand,
  writeShellApplication,
  typespec-python-cli,
}:

let
  output = "packages/tool-io/src/tool_io/commands";

  commands = runCommand "tool-io-commands" { } ''
    export HOME=$TMPDIR
    cp -r ${../../packages/tool-io/spec} spec
    chmod -R u+w spec
    mkdir node_modules
    ln -s ${typespec-python-cli} node_modules/typespec-python-cli
    ln -s ${../../packages/typespec-access} node_modules/typespec-access
    ${typespec-python-cli}/node_modules/.bin/tsp compile spec/commands/main.tsp \
      --emit ${typespec-python-cli} \
      --option typespec-python-cli.emitter-output-dir=$out
  '';
in
writeShellApplication {
  name = "tool-io-commands";
  runtimeInputs = [ git ];
  text = ''
    root="$(git rev-parse --show-toplevel)"
    mkdir -p "$root/${output}"
    cp -R ${commands}/. "$root/${output}"
    chmod -R u+w "$root/${output}"
  '';
}
