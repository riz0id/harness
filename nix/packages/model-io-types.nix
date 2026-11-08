{
  runCommand,
  writeShellApplication,
  typespec-python-models,
}:

let
  types = runCommand "model-io-types" { } ''
    export HOME=$TMPDIR
    ${typespec-python-models}/node_modules/.bin/tsp compile ${../../packages/model-io/spec}/main.tsp \
      --emit ${typespec-python-models} \
      --option typespec-python-models.emitter-output-dir=$out \
      --option typespec-python-models.output-file=types.py
  '';
in
writeShellApplication {
  name = "model-io-types";
  text = ''
    install -m 644 ${types}/types.py packages/model-io/src/model_io/types.py
  '';
}
