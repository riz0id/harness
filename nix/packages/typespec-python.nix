{ lib, buildNpmPackage }:

let
  root = ../..;

  emitter = directory: [
    (directory + "/package.json")
    (directory + "/tsconfig.json")
    (directory + "/src")
    (directory + "/lib")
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
      ++ emitter (root + "/packages/typespec-python-models")
      ++ emitter (root + "/packages/typespec-python-cli")
    );
  };

  npmDepsHash = "sha256-JMhDeVyQullH++kCL4W4DF0TSFjySbqA4JufGazjgHg=";

  dontNpmPrune = true;

  installPhase = ''
    runHook preInstall
    mkdir -p $out
    cp -r package.json node_modules packages $out/
    runHook postInstall
  '';
}
