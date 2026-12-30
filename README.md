# GEZEITENKLINGE ("Tideblade") – Level 1: The Causeway

[Deutsche Fassung](README.de.md)

A side-scrolling sword-fighting game with huge characters for the **Amiga 500** (OCS, 512 KB chip + 512 KB expansion, PAL),
written entirely in 68000 assembly and running at 50 frames per second. One level, complete with an end boss.

![Title screen](bilder/titel.png)
![Ankermann, the end boss](bilder/ankermann.png)

JORUN, keeper of the beacon, holds a causeway across the tidal flats from sunset into the moonlit night.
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

**ESC** returns to the title. **R** shows the raster time (the border turns red once the frame is done).
A demo starts after 30 seconds on the title screen. Lanterns on the ground heal.

| Enemy | Attack | Answer |
|---|---|---|
| Stranddieb (beach thief) | high thrust / low hook | crouch / jump, or parry |
| Scherenmann (claw man) | snap; guards against the slash | parry, overhead chop, low sweep |
| Ankermann (anchor man, boss) | anchor slam, **cannot be parried** / swing | step back / crouch or parry |

![Two beach thieves](bilder/stranddiebe.png)
![Claw men](bilder/scherenmann.png)

## What the hardware does

| Part | Use |
|---|---|
| Playfields | Dual playfield, 3+3 bitplanes, 304 × 208 visible |
| Per-line parallax | 130 floor lines, each with its own speed (true perspective), plus 4 bands above. One `BPLCON1` (fine) and one `BPL2MOD` (word jump) per line |
| Foreground | Rocks and kelp at speed 1.5 in the front playfield, no blitter needed |
| Colours | 7 background colours rewritten on every raster line; the light moves from sunset to night in 8 steps as you walk |
| Sprites | Jorun is made of 4 attached sprite pairs: 64 pixels wide, 15 colours of her own, no blitter time for the body |
| Blitter | Enemies, posts, blade and captions, fed by an interrupt-driven queue while the CPU keeps working |
| Paula | 4 channels. Low-pass and reverb of the melody are baked into the sample |
| Disk | Own boot block and MFM track loader, no operating system |

Measured with two enemies on screen: 0 dropped frames in 1359, at most 310 of the 312 raster lines used.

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
