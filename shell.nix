# SPDX-License-Identifier: GPL-3.0-or-later
# Development shell for non-flake users:  nix-shell
{ pkgs ? import <nixpkgs> { } }:
pkgs.mkShell {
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
}
