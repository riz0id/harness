{
  lib,
  git,
  runCommand,
  writeShellApplication,
  typespec-python-models,
  typespec-tool-schemas,
}:

let
  libraries = [
    ../packages/sandbox
  ];

  install = library: ''
    mkdir node_modules/${baseNameOf library}
    cp ${library + "/package.json"} node_modules/${baseNameOf library}/package.json
    cp ${library + "/pyproject.toml"} node_modules/${baseNameOf library}/pyproject.toml
    cp -r ${library + "/spec"} node_modules/${baseNameOf library}/spec
  '';
in
package:

let
  name = "${baseNameOf package}-types";
  module = (lib.importTOML (package + "/pyproject.toml")).tool.uv.build-backend.module-name;
  output = "packages/${baseNameOf package}/src/${module}/spec";
  schema = "packages/${baseNameOf package}/schema";

  types = runCommand name { } ''
    export HOME=$TMPDIR
    cp -r ${package + "/spec"} spec
    chmod -R u+w spec
    mkdir node_modules
    ln -s ${typespec-python-models} node_modules/typespec-python-models
    ${lib.concatMapStrings install (lib.filter (library: library != package) libraries)}
    ${typespec-python-models}/node_modules/.bin/tsp compile spec/main.tsp \
      --emit ${typespec-python-models} \
      --emit ${typespec-tool-schemas} \
      --option typespec-python-models.emitter-output-dir=$out \
      --option typespec-tool-schemas.emitter-output-dir=$out
  '';
in
writeShellApplication {
  inherit name;
  runtimeInputs = [ git ];
  text = ''
    root="$(git rev-parse --show-toplevel)"
    mkdir -p "$root/${output}"
    cp -R ${types}/spec/. "$root/${output}"
    chmod -R u+w "$root/${output}"
    if [ -d ${types}/schema ]; then
      mkdir -p "$root/${schema}"
      cp -R ${types}/schema/. "$root/${schema}"
      chmod -R u+w "$root/${schema}"
    fi
  '';
}
