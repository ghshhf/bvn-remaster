# Bleach vs Naruto — Enhanced Windows Build

A patching and asset toolchain for the AIR/Flash build of *Bleach vs Naruto*, repackaged as a standalone Windows game with a set of optional enhancements.

## What this is

The original game is a GPL-3.0 AIR/Flash title. This repository collects the scripts and generated assets used to patch its SWF files, plus the configuration needed to run it natively on Windows. It is an integration and modification toolkit, not an official release.

Character designs, artwork, and game assets belong to their respective rights holders. All generated material here is for non-commercial, personal, and educational use.

## Features

- Standalone Windows launcher (game / spectator / exit)
- Stronger AI with configurable difficulty, spectator mode, and training mode
- Game-mute toggle, combo scaling, damage tuning, hit-feel and screen-shake tweaks
- Original characters with independent portrait slots and locally generated HD portraits
- AI-redrawn stage backgrounds at higher resolution

## Layout

- `*.py` — patch/injection and asset-generation scripts
- `*.md` — toolchain notes and reports
- `bvn_oc_assets/` — generated character portraits, HD backgrounds, and data
- `bvn_patched_game/assets/config/` — game configuration XML
- `bvn_patched_game/assets/map/` — patched stage SWFs

## License

GPL-3.0, following the upstream project. See `LICENSE`.
