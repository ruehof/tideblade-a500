# GEZEITENKLINGE ("Tideblade")

[Deutsche Fassung](README.de.md)

A side-scrolling sword-fighting game with huge characters for the **Amiga 500** (OCS, 512 KB chip + 512 KB expansion, PAL),
written entirely in 68000 assembly and running at 50 frames per second. Three levels, each with its own end boss, enemies and music.

![Title screen](bilder/titel.png)
![Ankermann, boss of level 1](bilder/ankermann.png)
![Harpunier, boss of level 2](bilder/harpunier.png)
![Glutfürst, boss of level 3](bilder/glutfuerst.png)

JORUN, keeper of the beacon, holds a causeway across the tidal flats from sunset into the moonlit night, then fights
through the harbour town of Salzhafen and into the Glutburg, a castle lit by torches and flickering fire. It is so hot in there that
she takes off her coat and fights in a steel harness.
Name, characters, graphics, level and music are original creations. In-game text is German.
Made with Claude (Anthropic) as programmer and artist, from ideas and play-testing by ruehof.

## Testers with a real A500 wanted!

So far the game has only been tested in the cycle-exact WinUAE emulator with the free AROS ROM, never on real hardware or with an
original Kickstart. If you own an A500 with 1 MB, please try `GEZEITENKLINGE.adf` and open an issue. Useful details:

- Kickstart version, type of memory expansion, floppy drive or Gotek
- Does it boot and load all the way to the title screen?
- Is the scrolling smooth, or do you see flicker or stray lines?
- Do music and effects sound right?

## Running it

- **Real Amiga:** write the ADF to a disk or put it on a Gotek. It boots by itself.
- **Windows:** install [WinUAE](https://www.winuae.net) and double-click `start.bat`.
- **Other emulators:** A500, OCS, 68000, 512 KB chip + 512 KB slow RAM, PAL, ADF in DF0.

## Controls

Joystick in port 2, or **WASD** + **F**, or cursor keys + space. Jorun always faces right.

| Input | Move |
|---|---|
| left / right | walk |
| up / down | jump / crouch |
| fire | slash |
| right + fire | overhead chop: strong, breaks the claw guard |
| down + fire | low sweep, goes under the claw guard |
| hold left + fire | parry |
| fire while jumping | air strike |

**Left / right** on the title screen selects the level. After a victory, score and lives carry over to the next one.

**ESC** returns to the title. **R** shows the raster time (the border turns red once the frame is done).
A demo starts after 30 seconds on the title screen. Lanterns on the ground heal.

| Enemy | Attack | Answer |
|---|---|---|
| Stranddieb (beach thief) | high thrust / low hook | crouch / jump, or parry |
| Scherenmann (claw man) | snap; guards against the slash | parry, overhead chop, low sweep |
| Ankermann (anchor man, boss 1) | anchor slam, **cannot be parried** / swing | step back / crouch or parry |
| Nachtwache (night watch) | club / high lantern swing | parry / crouch |
| Harpunier (harpooner, boss 2) | high stab / low stab | crouch / jump, or parry |
| Burgwache (castle guard) | mace; guards against the slash | parry, overhead chop, low sweep |
| Glutfürst (ember lord, boss 3) | fire slam, **cannot be parried** / high flame swing | step back / crouch or parry |

![Two beach thieves](bilder/stranddiebe.png)
![Claw men](bilder/scherenmann.png)
![Night watch](bilder/nachtwache.png)
![Castle guards](bilder/burgwache.png)

## What the hardware does

| Part | Use |
|---|---|
| Playfields | Dual playfield, 3+3 bitplanes, 304 × 208 visible |
| Per-line parallax | Floor lines each with their own speed (true perspective), plus bands above; the castle ceiling is in perspective too. One `BPLCON1` (fine) and one `BPL2MOD` (word jump) per line |
| Foreground | Rocks and kelp at speed 1.5 in the front playfield, no blitter needed |
| Colours | 7 background colours rewritten on every raster line; the light changes in 8 steps as you walk. In the castle the brightness flickers and the torches burn purely by colour changes |
| Sprites | Jorun is made of 4 attached sprite pairs: 64 pixels wide, 15 colours of her own, no blitter time for the body |
| Blitter | Enemies, posts, blade and captions, fed by an interrupt-driven queue while the CPU keeps working |
| Paula | 4 channels, one song per level, still playing while loading. Low-pass and reverb of the melody are baked into the sample |
| Disk | Own boot block and MFM track loader, no operating system. Levels are loaded and unpacked in about 10 seconds |

Measured with two enemies on screen in all three levels: no dropped frames, at most 311 of the 312 raster lines used.

The figures are small 3D models, rendered on the PC with a signed distance field renderer in Python (`gfx/`).

## Building

You need Windows, Python 3 and [vasm](http://sun.hasenbraten.de/vasm/) (put `vasmm68k_mot.exe` into `tools/vasm/`).

```
pip install -r requirements.txt
python build.py
```

The first build renders all figures and takes one to two minutes. The test scripts in `tools/` expect `winuae64.exe` in `tools/winuae/`.
Design decisions, memory layout and limits are described in the [German README](README.de.md). Source comments are German.

## License

[MIT](LICENSE)
