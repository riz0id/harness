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
      --option typespec-python-models.emitter-output-dir=$out
  '';
in
writeShellApplication {
  name = "model-io-types";
  text = ''
    mkdir -p packages/model-io/src/model_io/spec
    cp -R ${types}/spec/. packages/model-io/src/model_io/spec
    chmod -R u+w packages/model-io/src/model_io/spec
  '';
}
