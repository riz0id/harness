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
    commands = final.typespec-python-cli;
    sandbox = final.typespec-python-models;
    tool-io = final.typespec-python-models;
  };

  generate = final.callPackage ./generate-types.nix { };
in
{
  inherit (unstable) ruff ty uv;

  typespec-python-models = final.callPackage ./packages/typespec-python-models.nix { };
  typespec-python-cli = final.callPackage ./packages/typespec-python-cli.nix { };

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
