# Blast Corps for 3DS

> **Version 0.3.** Blast Corps (N64, USA Rev 1) running natively on New 3DS / New 2DS XL at 30 fps. Not an emulator: the game's code is recompiled into a 3DS app (blastcorps-recomp + rt64-3ds).

![cover](images/cover.png)

## Support

Donations are very much appreciated, but never required: ☕ [ko-fi.com/mercuryuwu](https://ko-fi.com/mercuryuwu)

## Download

- [Download 0.3 (.zip, 4.6 MB)](https://github.com/MercuryUwU/blast-corps-3ds/raw/main/downloads/BlastCorps-3DS-v0.3.zip): `.cia` for FBI and `.3dsx` for the Homebrew Launcher. Also on the [Releases page](../../releases/latest).
- [Download only the .cia (2.9 MB)](https://github.com/MercuryUwU/blast-corps-3ds/raw/main/downloads/BlastCorps3DS.cia): a direct link, so it also works with FBI's *Remote Install* (scan a QR code of this link).

**No game is included.** You need your own Blast Corps (USA) (Rev 1) ROM, dumped from your own cartridge. Please don't ask for ROMs or post them in issues.

## Install
Your 3DS needs custom firmware (Luma3DS).
1. Copy the `3ds` folder to the root of your SD card.
2. Put your Blast Corps (USA) (Rev 1) ROM (.z64/.v64/.n64, any name) in `/3ds/BlastCorps/` (or `/roms/n64/`).
3. Install `BlastCorps3DS.cia` with FBI, or start the .3dsx from the Homebrew Launcher. The HOME Menu shows **v0.3** under the name.

## New in 0.3
- The version is shown on the HOME Menu and on the bottom screen at start.
- Save states (SELECT, Game page) are written safely so they survive a power-off.
- If the game ever hits an error, the message stays on the bottom screen until you press START, and the reason is written to `/3ds/BlastCorps/log.txt`.

## Fixed
- The game showed the N64 logo and then closed (0.2).
- Levels froze while loading (0.2).
- Sound was too slow in levels (0.2).
- Missing vehicles/buildings and black patches of ground in levels (0.2).

## Known issues
- Vehicle shadows are simple round shadows (the real vehicle-shaped shadows need render-to-texture, which the 3DS renderer can't do yet).
- The motion-blur trail effect is off for the same reason.
- The picture inside the agent's TV on the mission briefing screen is white (same reason).
- The picture is 4:3 with black bars at the sides (no widescreen).
- Old 3DS / 3DS XL / 2DS: not tested on a console, most likely slow.

## Controls

| 3DS | N64 |
|---|---|
| Circle Pad | Analog stick |
| D-Pad | D-Pad |
| A / B | A / B |
| L / R | Z / R |
| START | Start |
| X / Y / ZL / ZR | C-Up / C-Left / C-Down / C-Right |
| SELECT / touch screen | Settings on the bottom screen (Game page first: State slot, Save state, Load state) |

## Source code

The 3DS-specific code, patches and build notes are in [`source/`](source/) (see `BUILD.txt` there). No game code or data is included: the build recompiles your own ROM.

## Report a bug

Open a [bug report](../../issues/new?template=bug_report.yml) with your 3DS model, the app version and the log file `/3ds/BlastCorps/log.txt` or a photo of the screen.

## More 3DS ports

- [Beetle Adventure Racing! (N64)](https://github.com/MercuryUwU/beetle-adventure-racing-3ds)
- [Ogre Battle 64: Person of Lordly Caliber (N64)](https://github.com/MercuryUwU/ogre-battle-64-3ds)
- [Quest 64 (N64)](https://github.com/MercuryUwU/quest-64-3ds)
- **Blast Corps (N64)** ⬅ this repo
- [Hybrid Heaven (N64)](https://github.com/MercuryUwU/hybrid-heaven-3ds)
- [Chase H.Q. II (Genesis)](https://github.com/MercuryUwU/chase-hq-2-3ds)

## Credits and licenses

- 3DS port and testing: [MercuryUwU](https://github.com/MercuryUwU)
- [blastcorps-recomp](https://github.com/SlaveOfIDO/blastcorps-recomp) by SlaveOfIDO and contributors (GPL-3.0)
- [N64Recomp](https://github.com/N64Recomp/N64Recomp) and N64ModernRuntime by Wiseguy and contributors
- [rt64-3ds](https://github.com/oneup03/rt64-3ds) by oneup03, based on [RT64](https://github.com/rt64/rt64)
- [devkitPro](https://github.com/devkitPro), libctru and citro3d
- Icon: original artwork made for this project (no game art used)

This project is GPL-3.0 (see LICENSE); third-party parts keep their own licenses.

Blast Corps is a trademark of its owners. This is a free fan project, not made, approved or supported by Nintendo, Sega or the game's publishers. **No ROMs or game files are included or shared here.**
