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
    sandbox = "typespec-python-models";
    tool-io = "typespec-python-models";
  };

  generate = final.callPackage ./generate-types.nix { };
in
{
  inherit (unstable) ruff ty uv;

  typespec-python = final.callPackage ./packages/typespec-python.nix { };

  shell-lang = final.python314Packages.callPackage ./packages/shell-lang.nix {
    inherit (final) uv;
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
