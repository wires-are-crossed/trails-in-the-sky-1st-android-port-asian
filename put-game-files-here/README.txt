Trails in the Sky 1st Chapter on Android - put your game files here
===================================================================

Example folder layout (any file names work):

  put-game-files-here/
  ├── <base_game>.nsp/.xci       Asia 01001E9023920000 (v0)  OR  Global 01002C9022770000 (v0)
  ├── <update>.nsp/.xci          Asia 1.0.6.1 (v393216)      OR  Global 1.0.7 (v393216)
  ├── prod.keys                  Keys dumped from your own Nintendo Switch
  └── <dlc>.nsp/.nsz             (Optional) One file per DLC

Put these three things into this folder (any file names are fine):

  Asia (CLE):
    1. the base game     title 01001E9023920000  v0         NSP, NSZ, XCI or XCZ
    2. update 1.0.6.1    title 01001E9023920800  v393216    NSP, NSZ, XCI or XCZ
    3. prod.keys         the keys of YOUR OWN console

  OR Global (GungHo):
    1. the base game     title 01002C9022770000  v0         NSP, NSZ, XCI or XCZ
    2. update 1.0.7      title 01002C9022770800  v393216    NSP, NSZ, XCI or XCZ
    3. prod.keys         the keys of YOUR OWN console

Optional:

    4. your DLC          NSP or NSZ, one file for each DLC
                         (same-region, or US DLC 01002C9022771xxx on Asia with
                          "Allow cross-region DLC" enabled in the GUI)

Then, one folder up, launch the desktop GUI:
  - Windows:       double-click launch.bat  (or run: python porter_gui.py)
  - macOS / Linux: run ./launch.sh          (or legacy Global-only ADB CLI: ./setup.sh)

Your files are only read. Nothing is uploaded.
Everything in this folder except this README is ignored by Git: never commit game files or keys.
Dump the game and the keys from a Switch you own; they are never shared by this project.
