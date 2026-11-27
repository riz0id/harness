# The `nix develop` shell. This is the single source of truth for the Python
# interpreter and the Astral tooling; uv is forbidden from downloading a CPython
# of its own so the two can never drift apart.
#
# `mkShell` rather than `mkShellNoCC` so a C toolchain is available for the
# occasional sdist that has to compile.
{ pkgs }:

let
  inherit (pkgs) lib;

  # pkgs.python3 is still 3.13 on nixos-26.05, so ask for 3.14 explicitly.
  python = pkgs.python314;
  pythonBin = "${python}/bin/${python.executable}";
in
pkgs.mkShell {
  name = "llm-harness";

  packages = [
    python
    pkgs.uv
    pkgs.ruff
    pkgs.ty
    pkgs.nixfmt
    pkgs.nodejs_latest
  ];

  env = {
    # Make uv use *this* interpreter and never fetch one of its own.
    UV_PYTHON = pythonBin;
    UV_PYTHON_DOWNLOADS = "never";
    UV_PYTHON_PREFERENCE = "only-system";
    UV_PROJECT_ENVIRONMENT = ".venv";
    PYTHONDONTWRITEBYTECODE = "1";
  };

  shellHook =
    ''
      export VIRTUAL_ENV="$PWD/.venv"
      export PATH="$VIRTUAL_ENV/bin:$PATH"
      if [ ! -e "$PWD/node_modules/typespec-python-cli" ] || [ "$PWD/package-lock.json" -nt "$PWD/node_modules/.package-lock.json" ]; then
        npm install --prefix "$PWD" --no-audit --no-fund --silent || echo "warning: npm install failed; TypeSpec editor links may be missing" >&2
      fi
    ''
    # manylinux wheels expect libstdc++/zlib on the loader path. No-op on Darwin.
    + lib.optionalString pkgs.stdenv.hostPlatform.isLinux ''
      export LD_LIBRARY_PATH="${
        lib.makeLibraryPath [
          pkgs.stdenv.cc.cc
          pkgs.zlib
        ]
      }''${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    ''
    + ''
      echo "llm-harness · $(${pythonBin} -V) · uv $(uv --version | cut -d' ' -f2) · ruff $(ruff --version | cut -d' ' -f2) · ty $(ty --version | cut -d' ' -f2)"
      echo "  uv sync --all-packages    # create/refresh ./.venv"
      echo "  uv run --group docs sphinx-build -b html docs docs/_build/html"
    '';
}
