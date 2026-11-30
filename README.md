# Zaman Games Converter (محوّل ألعاب زمان)

Windows desktop app that converts your own game disc images into CHD, one compressed file per disc.

- Convert .cue/.bin/.gdi/.toc (CD) and .iso (DVD) to CHD through the official chdman tool (pinned MAME release, sha256-verified on download).
- Accepts .zip/.7z/.rar archives: extracts, then converts what is inside.
- Optional cover-art match beside each converted CHD (libretro thumbnails, chosen system only).
- Queue with per-file progress and cancel, plus a CHD verify tool.
- Arabic-first RTL UI, PySide6 (Qt) native Windows app.

Proprietary software - (c) 2026 Sana Software. All rights reserved. Not open source.
Convert only discs you own. The app ships with no games and no system files.

## Development
- `pip install -r requirements.txt`
- Tests: `pytest -q`
- Run: `python -m app.main`
- Build (on Windows, by hand, no GitHub Actions): `pyinstaller --noconfirm zamangames-converter.spec`, then zip the output folder `dist/ZamanGamesConverter` as `ZamanGamesConverter-portable-<version>.zip` (exe at the zip root, as the launcher's pin in zamangames-windows `data/emulator-pins.json` expects). Release: upload the zip to https://github.com/ZamanGame/zamangames-converter-releases.
- Repos: code here (private), binaries in zamangames-converter-releases (public).
