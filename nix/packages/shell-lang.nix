{
  lib,
  buildPythonPackage,
  bashlex,
  uv,
}:

let
  root = ../../packages/shell-lang;
  project = (lib.importTOML (root + "/pyproject.toml")).project;
in
buildPythonPackage {
  pname = project.name;
  inherit (project) version;
  pyproject = true;

  src = lib.fileset.toSource {
    inherit root;
    fileset = lib.fileset.unions [
      (root + "/pyproject.toml")
      (root + "/src")
    ];
  };

  nativeBuildInputs = [ uv ];

  dependencies = [ bashlex ];

  buildPhase = ''
    runHook preBuild
    export UV_CACHE_DIR=$TMPDIR/uv-cache
    uv build --wheel --offline --no-config --out-dir dist
    runHook postBuild
  '';

  pythonImportsCheck = [ "shell_lang" ];
}
