{
  runCommand,
  writeShellApplication,
  typespec-python-models,
}:

let
  types = runCommand "tool-io-types" { } ''
    export HOME=$TMPDIR
    cp -r ${../../packages/tool-io/spec} spec
    chmod -R u+w spec
    mkdir node_modules
    ln -s ${typespec-python-models} node_modules/typespec-python-models
    ${typespec-python-models}/node_modules/.bin/tsp compile spec/main.tsp \
      --emit ${typespec-python-models} \
      --option typespec-python-models.emitter-output-dir=$out
  '';
in
writeShellApplication {
  name = "tool-io-types";
  text = ''
    mkdir -p packages/tool-io/src/tool_io/spec
    cp -R ${types}/spec/. packages/tool-io/src/tool_io/spec
    chmod -R u+w packages/tool-io/src/tool_io/spec
  '';
}
