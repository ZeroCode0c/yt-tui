{
  description = "yt-tui: interactive terminal interface for yt-dlp";

  inputs.nixpkgs.url = "github:nixos/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAll = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      packages = forAll (pkgs:
        let py = pkgs.python3Packages; in rec {
          yt-tui = py.buildPythonApplication {
            pname = "yt-tui";
            version = "0.1.0";
            pyproject = true;
            src = self;
            build-system = [ py.hatchling ];
            dependencies = [ py.rich py.textual py.yt-dlp ];
            nativeCheckInputs = [ py.pytestCheckHook py.babel ]; # babel: the i18n tests read the .po/.mo catalogs
            preCheck = "export HOME=$TMPDIR";
            # FFmpeg merges video and audio and converts to MP3.
            makeWrapperArgs = [ "--prefix" "PATH" ":" (pkgs.lib.makeBinPath [ pkgs.ffmpeg ]) ];
            meta = {
              description = "Interactive terminal interface for yt-dlp";
              homepage = "https://github.com/ZeroCode0c/yt-tui";
              license = pkgs.lib.licenses.mit;
              mainProgram = "yt-tui";
            };
          };
          default = yt-tui;
        });
    };
}
