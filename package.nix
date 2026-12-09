# SPDX-License-Identifier: GPL-3.0-or-later
{ lib
, stdenv
, python3
, gtk3
, gobject-introspection
, wrapGAppsHook3
, at-spi2-core
, adwaita-icon-theme
, gsettings-desktop-schemas
, speechd
, espeak-ng
, gst_all_1
}:

let
  pythonEnv = python3.withPackages (ps: [ ps.pygobject3 ps.pycairo ]);
in
stdenv.mkDerivation {
  pname = "sona-kids-education";
  version = "1.5.0";

  src = lib.fileset.toSource {
    root = ./.;
    fileset = lib.fileset.unions [ ./sona_kids_education ./data ./README.md ./LICENSE ];
  };

  nativeBuildInputs = [ wrapGAppsHook3 gobject-introspection ];
  buildInputs = [
    gtk3
    at-spi2-core
    adwaita-icon-theme
    gsettings-desktop-schemas
    pythonEnv
    gst_all_1.gstreamer
    gst_all_1.gst-plugins-base
    gst_all_1.gst-plugins-good
  ];

  dontBuild = true;
  dontConfigure = true;

  installPhase = ''
    runHook preInstall

    mkdir -p $out/share/sona-kids-education $out/bin \
             $out/share/applications $out/share/doc/sona-kids-education
    cp -r sona_kids_education $out/share/sona-kids-education/
    install -Dm644 data/org.sona.KidsEducation.desktop \
      $out/share/applications/org.sona.KidsEducation.desktop
    install -Dm644 data/org.sona.KidsEducation.svg \
      $out/share/icons/hicolor/scalable/apps/org.sona.KidsEducation.svg
    install -Dm644 README.md $out/share/doc/sona-kids-education/README.md
    install -Dm644 LICENSE $out/share/doc/sona-kids-education/LICENSE

    cat > $out/bin/sona-kids-education <<EOF
    #!${stdenv.shell}
    export PYTHONPATH=$out/share/sona-kids-education:\$PYTHONPATH
    exec ${pythonEnv}/bin/python3 -m sona_kids_education "\$@"
    EOF
    chmod +x $out/bin/sona-kids-education

    runHook postInstall
  '';

  # Speech tools (spd-say / espeak-ng) must be on PATH at runtime.
  preFixup = ''
    gappsWrapperArgs+=(--prefix PATH : ${lib.makeBinPath [ speechd espeak-ng ]})
  '';

  meta = with lib; {
    description = "Letters, numbers, shapes and more for blind and sighted children";
    license = licenses.gpl3Plus;
    platforms = platforms.linux;
    mainProgram = "sona-kids-education";
  };
}
