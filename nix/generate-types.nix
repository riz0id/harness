{
  lib,
  git,
  ruff,
  runCommand,
  writeShellApplication,
  typespec-python,
}:

let
  sandbox = lib.fileset.toSource {
    root = ../packages/sandbox;
    fileset = lib.fileset.unions [
      ../packages/sandbox/package.json
      ../packages/sandbox/pyproject.toml
      ../packages/sandbox/spec
    ];
  };
in
{ package, emitter }:

let
  name = "${baseNameOf package}-types";
  project = (lib.importTOML (package + "/pyproject.toml")).project.name;
  module = lib.replaceStrings [ "-" ] [ "_" ] project;
  output = "packages/${baseNameOf package}/src/${module}/spec";

  types = runCommand name { } ''
    export HOME=$TMPDIR
    cp -r ${package + "/spec"} spec
    mkdir node_modules
    ln -s ${typespec-python}/packages/typespec-python ${typespec-python}/packages/typespec-python-* node_modules
    cp -r ${sandbox} node_modules/sandbox
    ${typespec-python}/node_modules/.bin/tsp compile spec/main.tsp \
      --emit ${typespec-python}/packages/${emitter} \
      --option ${emitter}.emitter-output-dir=$out
    cp ${../pyproject.toml} pyproject.toml
    ${lib.getExe ruff} check --no-cache --config pyproject.toml --select I --fix $out
    ${lib.getExe ruff} format --no-cache --config pyproject.toml $out
  '';
in
writeShellApplication {
  inherit name;
  runtimeInputs = [ git ];
  passthru.current = runCommand "${name}-current" { } ''
    diff -r ${types}/spec ${../. + "/${output}"}
    touch $out
  '';
  text = ''
    root="$(git rev-parse --show-toplevel)"
    mkdir -p "$root/${output}"
    cp -R ${types}/spec/. "$root/${output}"
    chmod -R u+w "$root/${output}"
  '';
}
