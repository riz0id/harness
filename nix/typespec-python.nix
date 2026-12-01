{
  lib,
  git,
  ruff,
  runCommand,
  writeShellApplication,
  typespec-python-models,
  typespec-python-cli,
  emitter,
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

  types = runCommand name { } ''
    export HOME=$TMPDIR
    cp -r ${package + "/spec"} spec
    chmod -R u+w spec
    mkdir node_modules
    ln -s ${typespec-python-models} node_modules/typespec-python-models
    ln -s ${typespec-python-cli} node_modules/typespec-python-cli
    ${lib.concatMapStrings install (lib.filter (library: library != package) libraries)}
    ${typespec-python-models}/node_modules/.bin/tsp compile spec/main.tsp \
      --emit ${emitter} \
      --option ${lib.getName emitter}.emitter-output-dir=$out
    ${lib.getExe ruff} check --isolated --no-cache --select I --fix $out
    cp ${../pyproject.toml} pyproject.toml
    ${lib.getExe ruff} format --no-cache --config pyproject.toml $out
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
  '';
}
