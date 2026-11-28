{ lib, buildNpmPackage }:

let
  root = ../../packages/typespec-python-cli;
in
buildNpmPackage {
  pname = "typespec-python-cli";
  version = "0.0.0";

  src = lib.fileset.toSource {
    inherit root;
    fileset = lib.fileset.unions [
      (root + "/package.json")
      (root + "/package-lock.json")
      (root + "/tsconfig.json")
      (root + "/src")
      (root + "/lib")
    ];
  };

  npmDepsHash = "sha256-Jv61vkFwsO57FvnfaFuPGFl/uc3DNZWMl6626PGjY3g=";

  dontNpmPrune = true;

  installPhase = ''
    runHook preInstall
    mkdir -p $out
    cp -r package.json dist lib node_modules $out/
    ln -s ${../../packages/typespec-access} $out/node_modules/typespec-access
    runHook postInstall
  '';
}
