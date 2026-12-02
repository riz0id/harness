{ lib, buildNpmPackage }:

let
  root = ../..;

  emitter = directory: [
    (directory + "/package.json")
    (directory + "/tsconfig.json")
    (directory + "/src")
    (directory + "/lib")
  ];

  library = directory: [
    (directory + "/package.json")
    (directory + "/tsconfig.json")
    (directory + "/src")
  ];
in
buildNpmPackage {
  pname = "typespec-python";
  version = "0.0.0";

  src = lib.fileset.toSource {
    inherit root;
    fileset = lib.fileset.unions (
      [
        (root + "/package.json")
        (root + "/package-lock.json")
        (root + "/tsconfig.base.json")
        (root + "/packages/sandbox/package.json")
      ]
      ++ library (root + "/packages/typespec-python")
      ++ emitter (root + "/packages/typespec-python-models")
      ++ emitter (root + "/packages/typespec-python-cli")
    );
  };

  npmDepsHash = "sha256-GrqQKJM2pyHliIIoFkj6oZ2PXXS3LCgAYbS40usE00w=";

  dontNpmPrune = true;

  installPhase = ''
    runHook preInstall
    mkdir -p $out
    cp -r package.json node_modules packages $out/
    runHook postInstall
  '';
}
