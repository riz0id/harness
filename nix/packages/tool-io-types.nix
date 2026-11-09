{
  runCommand,
  writeShellApplication,
  typespec-python-models,
}:

let
  types = runCommand "tool-io-types" { } ''
    export HOME=$TMPDIR
    ${typespec-python-models}/node_modules/.bin/tsp compile ${../../packages/tool-io/spec}/main.tsp \
      --emit ${typespec-python-models} \
      --option typespec-python-models.emitter-output-dir=$out \
      --option typespec-python-models.output-file=types.py
  '';
in
writeShellApplication {
  name = "tool-io-types";
  text = ''
    install -m 644 ${types}/types.py packages/tool-io/src/tool_io/types.py
  '';
}
