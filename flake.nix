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

      forAllSystems =
        f:
        nixpkgs.lib.genAttrs systems (
          system:
          f (
            import nixpkgs {
              inherit system;
              overlays = [ (import ./nix/overlay.nix { inherit nixpkgs-unstable; }) ];
            }
          )
        );
    in
    {
      devShells = forAllSystems (pkgs: {
        default = import ./nix/devshell.nix { inherit pkgs; };
      });

      apps = forAllSystems (pkgs: {
        model-io-types = {
          type = "app";
          program = pkgs.lib.getExe pkgs.model-io-types;
        };

        sandbox-types = {
          type = "app";
          program = pkgs.lib.getExe pkgs.sandbox-types;
        };

        tool-io-commands = {
          type = "app";
          program = pkgs.lib.getExe pkgs.tool-io-commands;
        };

        tool-io-types = {
          type = "app";
          program = pkgs.lib.getExe pkgs.tool-io-types;
        };

        types = {
          type = "app";
          program = pkgs.lib.getExe pkgs.types;
        };
      });
    };
}
