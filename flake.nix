# SPDX-License-Identifier: GPL-3.0-or-later
{
  description = "Sona Kids Education - accessible learning apps for blind and sighted learners";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" ];
      forAll = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      packages = forAll (pkgs: rec {
        sona-kids-education = pkgs.callPackage ./package.nix { };
        default = sona-kids-education;
      });

      apps = forAll (pkgs: rec {
        sona-kids-education = {
          type = "app";
          program = "${self.packages.${pkgs.system}.default}/bin/sona-kids-education";
        };
        default = sona-kids-education;
      });

      devShells = forAll (pkgs: {
        default = pkgs.mkShell {
          nativeBuildInputs = [ pkgs.wrapGAppsHook3 pkgs.gobject-introspection ];
          buildInputs = [
            pkgs.gtk3
            pkgs.at-spi2-core
            pkgs.adwaita-icon-theme
            pkgs.gsettings-desktop-schemas
            pkgs.speechd
            pkgs.espeak-ng
            pkgs.gst_all_1.gstreamer
            pkgs.gst_all_1.gst-plugins-base
            pkgs.gst_all_1.gst-plugins-good
            (pkgs.python3.withPackages (ps: [ ps.pygobject3 ps.pycairo ]))
          ];
        };
      });

      # For NixOS users: add `sona-kids-education.overlays.default` or use
      # `environment.systemPackages = [ sona-kids-education.packages.${system}.default ];`
      overlays.default = final: prev: {
        sona-kids-education = final.callPackage ./package.nix { };
      };
    };
}
