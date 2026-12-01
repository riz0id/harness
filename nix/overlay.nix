# Pull only the fast-moving Astral tools from nixpkgs-unstable, so `pkgs.ruff`,
# `pkgs.ty` and `pkgs.uv` are the newer builds everywhere downstream while the
# rest of the tree stays on the stable release.
{ nixpkgs-unstable }:

final: prev:
let
  unstable = import nixpkgs-unstable {
    inherit (prev.stdenv.hostPlatform) system;
    config = { };
  };
in
{
  inherit (unstable) ruff ty uv;

  typespec-python-models = final.callPackage ./packages/typespec-python-models.nix { };
  typespec-python-cli = final.callPackage ./packages/typespec-python-cli.nix { };
  typespec-python = final.callPackage ./typespec-python.nix { emitter = final.typespec-python-models; };
  typespec-cli = final.callPackage ./typespec-python.nix { emitter = final.typespec-python-cli; };
  commands-types = final.callPackage ./packages/commands-types.nix { };
  model-io-types = final.callPackage ./packages/model-io-types.nix { };
  sandbox-types = final.callPackage ./packages/sandbox-types.nix { };
  tool-io-types = final.callPackage ./packages/tool-io-types.nix { };
  types = final.callPackage ./packages/types.nix { };
}
