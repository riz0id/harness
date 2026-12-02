{
  description = "llm-harness — an LLM agent harness in Python";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.05";
    nixpkgs-unstable.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs =
    { nixpkgs, nixpkgs-unstable, ... }:
    let
      systems = [
        "aarch64-darwin"
        "x86_64-darwin"
        "aarch64-linux"
        "x86_64-linux"
      ];

      pkgsFor = nixpkgs.lib.genAttrs systems (
        system:
        import nixpkgs {
          inherit system;
          overlays = [ (import ./nix/overlay.nix { inherit nixpkgs-unstable; }) ];
        }
      );

      forAllSystems = f: nixpkgs.lib.mapAttrs (_: f) pkgsFor;
    in
    {
      devShells = forAllSystems (pkgs: {
        default = import ./nix/shell.nix { inherit pkgs; };
      });

      packages = forAllSystems (
        pkgs:
        pkgs.type-generators
        // {
          inherit (pkgs) types typespec-python-models typespec-python-cli;
        }
      );

      checks = forAllSystems (
        pkgs: nixpkgs.lib.mapAttrs (_: generator: generator.current) pkgs.type-generators
      );
    };
}
