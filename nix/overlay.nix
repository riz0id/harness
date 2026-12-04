# Pull only the fast-moving Astral tools from nixpkgs-unstable, so `pkgs.ruff`,
# `pkgs.ty` and `pkgs.uv` are the newer builds everywhere downstream while the
# rest of the tree stays on the stable release.
{ nixpkgs-unstable }:

final: prev:
let
  inherit (prev) lib;

  unstable = import nixpkgs-unstable {
    inherit (prev.stdenv.hostPlatform) system;
    config = { };
  };

  emitters = {
    commands = "typespec-python-cli";
    model-io = "typespec-python-models";
    sandbox = "typespec-python-models";
    tool-io = "typespec-python-models";
  };

  generate = final.callPackage ./generate-types.nix { };

  pythonPackages = final.python314Packages;

  pythonPackage = pythonPackages.callPackage ./python-package.nix {
    inherit (final) uv;
  };

  click = pythonPackages.click.overridePythonAttrs (_: {
    inherit (unstable.python314Packages.click) version src;
  });

  pygtrie = pythonPackages.pygtrie.overridePythonAttrs (_: rec {
    version = "2.6.2";
    src = final.fetchPypi {
      pname = "pygtrie";
      inherit version;
      hash = "sha256-h5JkWXdD71K/gPLf8IU2QIjAhIriJUTbldrSv1LgZHE=";
    };
  });

  sandbox = pythonPackage {
    package = ../packages/sandbox;
    dependencies = [ pygtrie ];
  };

  commands = pythonPackage {
    package = ../packages/commands;
    dependencies = [
      click
      sandbox
    ];
  };
in
{
  inherit (unstable) ruff ty uv;

  typespec-python = final.callPackage ./packages/typespec-python.nix { };

  shell-lang = pythonPackage {
    package = ../packages/shell-lang;
    dependencies = [
      pythonPackages.bashlex
      click
      commands
      sandbox
    ];
  };

  type-generators = lib.mapAttrs' (
    name: emitter:
    lib.nameValuePair "${name}-types" (generate {
      inherit emitter;
      package = ../packages + "/${name}";
    })
  ) emitters;

  types = final.writeShellApplication {
    name = "types";
    text = lib.concatMapStringsSep "\n" lib.getExe (lib.attrValues final.type-generators);
  };
}
