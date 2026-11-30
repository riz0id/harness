{ lib, buildNpmPackage }:

let
  root = ../../packages/typespec-tool-schemas;
in
buildNpmPackage {
  pname = "typespec-tool-schemas";
  version = "0.0.0";

  src = lib.fileset.toSource {
    inherit root;
    fileset = lib.fileset.unions [
      (root + "/package.json")
      (root + "/package-lock.json")
      (root + "/tsconfig.json")
      (root + "/src")
    ];
  };

  npmDepsHash = "sha256-6wUFiQrDwmzhs4oB+uWaQ5NRj/ammstucAwTQIXfKXQ=";

  dontNpmPrune = true;

  installPhase = ''
    runHook preInstall
    mkdir -p $out
    cp -r package.json dist node_modules $out/
    runHook postInstall
  '';
}
