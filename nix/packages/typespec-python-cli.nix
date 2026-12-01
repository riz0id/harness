{
  lib,
  runCommand,
  typespec-python-models,
}:

let
  root = ../../packages/typespec-python-cli;

  src = lib.fileset.toSource {
    inherit root;
    fileset = lib.fileset.unions [
      (root + "/package.json")
      (root + "/tsconfig.json")
      (root + "/src")
      (root + "/lib")
    ];
  };
in
runCommand "typespec-python-cli" { } ''
  mkdir -p $out/node_modules
  cp -r ${src}/. $out
  ln -s ${typespec-python-models} $out/node_modules/typespec-python-models
  ln -s ${typespec-python-models}/node_modules/@typespec $out/node_modules/@typespec
  ln -s ${typespec-python-models}/node_modules/@types $out/node_modules/@types
  ${typespec-python-models}/node_modules/.bin/tsc -p $out
''
