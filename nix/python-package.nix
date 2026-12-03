{
  lib,
  buildPythonPackage,
  uv,
}:

{ package, dependencies }:

let
  project = (lib.importTOML (package + "/pyproject.toml")).project;
in
buildPythonPackage {
  pname = project.name;
  inherit (project) version;
  pyproject = true;

  src = lib.fileset.toSource {
    root = package;
    fileset = lib.fileset.unions [
      (package + "/pyproject.toml")
      (package + "/src")
    ];
  };

  nativeBuildInputs = [ uv ];

  inherit dependencies;

  buildPhase = ''
    runHook preBuild
    export UV_CACHE_DIR=$TMPDIR/uv-cache
    uv build --wheel --offline --no-config --no-sources --out-dir dist
    runHook postBuild
  '';

  pythonImportsCheck = [ (lib.replaceStrings [ "-" ] [ "_" ] project.name) ];
}
