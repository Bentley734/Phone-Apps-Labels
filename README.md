# Phone Apps Labels

Reserves a minimum width of 256 layout units for the focused app's caption on the iFruit home screen. This keeps the label background from shrinking to two end caps while the caption is blank. The page controls, caption binding and grid stay in place.

## Build on Windows

Use a local copy of the supported PC game archive. The scripts check the archive length (481,544,304 bytes) and the exact home layout before writing. A different build or a conflicting layout mod will be rejected. Keep a separate backup of your archive.

1. Close the game and VODKA.
2. Place this repository's folder directly beside `data.rpf`. For example, `Game/Phone-Apps-Labels/layout.py` reads `Game/data.rpf`.
3. Install Python 3 and Node.js on PATH. Install 7-Zip in its standard Program Files location for the compression fallback. The reference output was reproduced with Python 3.14, Node.js 24.17 and 7-Zip 24.09.
4. Open PowerShell in the folder containing `layout.py` and run these commands in order.

```powershell
.\Label.ps1 -Action Status
python layout.py build
.\Label.ps1 -Action Install
python layout.py verify
```

Build reads the original layout and generates `original.zlib` and `label.zlib` locally. Keep these files with the scripts until you restore the original. They contain game data and are excluded from version control. If status already says **Updated home label**, use the existing backup to restore before rebuilding.

Install and restore each check the two files and the current block. Only the 4,032-byte home layout block is changed. The script reads it back and attempts a rollback if verification fails. If validation fails, check the game version, other layout mods, backup files and tool versions before proceeding. Do not change the expected hashes.

## Restore

Close the game and VODKA. Run `Restore.cmd` or the following command from the mod folder.

```powershell
.\Label.ps1 -Action Restore
```

## Source

- `layout.py` edits and validates the RBF tree. `streams.cjs` contains the local fixed-size zlib encoder.
- `audit.py` is an optional read-only helper that lists matching UI references in files given on its command line.
- `rbftree.py` comes from [hadobedo/FruitBasket](https://github.com/hadobedo/FruitBasket/blob/3d519f41dc1c8981ab6218a0101ecaf50346965e/sdk/layout/phonekit/rbftree.py) under the [GNU GPL v3](LICENSE).
