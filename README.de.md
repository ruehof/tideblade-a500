# TIDEBLADE

[English version](README.md)

Ein eigenständiges Schwertkampfspiel mit riesigen Figuren für den **Amiga 500** (OCS, 512 KB Chip + 512 KB Erweiterung, PAL),
komplett in 68000-Assembler. Name, Figuren, Grafik, Level und Musik sind eigene Schöpfungen.
Entstanden mit Claude (Anthropic) als Programmierer und Grafiker, nach Ideen und Spieltests von ruehof.
Die Texte im Spiel sind englisch. Bis Version 2.0 hieß es GEZEITENKLINGE und war deutsch.

![Titelbild](bilder/titel.png)
![Ankermann](bilder/ankermann.png)
![Salzhafen](bilder/harpunier.png)
![Glutburg](bilder/glutfuerst.png)

| Level | Ort | Endgegner |
|---|---|---|
| 1 The Causeway (Der Damm) | Küste, vom Abend zur Nacht | Anchor Man (Ankermann) |
| 2 Salt Harbour (Salzhafen) | Hafenstadt mit Fachwerk, von der Nacht zum Morgengrauen | Harpooner (Harpunier) |
| 3 Ember Keep (Glutburg) | Burghalle mit Fackeln und flackerndem Feuerschein; Jorun legt den Mantel ab und kämpft im Harnisch | Ember Lord (Glutfürst) |

**Starten:** [WinUAE](https://www.winuae.net) installieren und `start.bat` doppelklicken, oder `TIDEBLADE.adf` in einen anderen Emulator legen.

## Steuerung

Joystick in Port 2, oder **WASD** + **F**, oder Cursortasten + Leertaste. Jorun blickt immer nach rechts.

| Eingabe | Aktion |
|---|---|
| links / rechts | gehen |
| hoch / runter | springen / ducken |
| Feuer | Hieb |
| rechts + Feuer | Überkopfhieb, stark, durchbricht die Schere |
| runter + Feuer | tiefer Streich, geht unter der Schere durch |
| links + Feuer halten | parieren |
| Feuer im Sprung | Sprunghieb |

Im Titel wählt **links / rechts** das Level. Nach einem Sieg geht es mit Punkten und Leben ins nächste.

**ESC** = Titel. **R** = Rasterzeit-Anzeige (Rahmen rot, sobald das Bild fertig ist). Nach 30 s im Titel startet eine Vorführung.

## Gegner

| Gegner | Angriff | Gegenmittel |
|---|---|---|
| Beach Thief (Stranddieb) | hoher Stoß / tiefer Haken | ducken / springen, oder parieren |
| Claw Man (Scherenmann) | Schnapper; deckt den mittleren Hieb | parieren, Überkopfhieb, tiefer Streich |
| Anchor Man (Ankermann, Endgegner 1) | Ankerschlag, **nicht parierbar** / Schwinger | ausweichen / ducken, parieren |
| Night Watch (Nachtwache) | Keule / hoher Laternenschwung | parieren / ducken |
| Harpooner (Harpunier, Endgegner 2) | hoher Stich / tiefer Stich | ducken / springen, oder parieren |
| Ember Guard (Burgwache) | Streitkolben; deckt den mittleren Hieb | parieren, Überkopfhieb, tiefer Streich |
| Ember Lord (Glutfürst, Endgegner 3) | Feuerschlag, **nicht parierbar** / hoher Flammenschwung | ausweichen / ducken, parieren |

Laternen am Boden heilen.

## Was die Hardware tut

| Baustein | Einsatz |
|---|---|
| Playfields | Dual Playfield 3+3 Bitplanes, 304 × 208 sichtbar |
| Zeilen-Parallax | Bodenzeilen mit je eigenem Tempo (echte Perspektive), darüber Bänder; in der Burg auch die Decke perspektivisch. Je Zeile ein `BPLCON1` (fein) und ein `BPL2MOD` (Wortsprung) |
| Vordergrund | Felsen und Tang mit Tempo 1,5 im vorderen Playfield, ohne Blitter |
| Farben | 7 Hintergrundfarben je Rasterzeile neu; auf dem Weg wandert das Licht in 8 Stufen. In der Burg flackert die Helligkeit zufällig, die Fackeln brennen allein durch Farbwechsel |
| Sprites | Jorun besteht aus 4 gekoppelten Spritepaaren: 64 Pixel breit, 15 eigene Farben, keine Blitterzeit für den Körper |
| Blitter | Gegner, Pfosten, Klinge und Schriftzüge; Warteschlange per Interrupt, die CPU rechnet währenddessen weiter |
| Paula | 4 Kanäle, je Level ein eigenes Lied, das beim Laden weiterspielt; Effekte teilen sich Kanal 4. Tiefpass und Hall der Melodie sind ins Sample gerechnet, Töne vor Pausen klingen aus |

### Entscheidungen, die man kennen sollte

- **Jorun dreht sich nicht um.** Spiegelbilder hätten den Speicher für ihre 56 Bilder verdoppelt.
- **Höchstens zwei Gegner gleichzeitig**, mehr gibt der Bus nicht her: In sichtbaren Zeilen bleiben nur rund 60 von 227 Takten frei.
- **Pfosten stehen nie in einer Kampfzone.** Sonst bräuchten beide Gegner Masken-Blits und das Spiel fiele unter 50 Bilder/s.
  Wer `Waves1`–`3`, `Posts1`–`3` oder `Lamps1`–`3` in `src/game.i` ändert, muss danach neu messen.
- **Der zweite Gegner wartet mit Abstand**, bis der erste verschwunden ist. Auch das hält die 50 Bilder/s.
- **Schriftzeilen liegen vor den Sprites** (`BPLCON2` per Copper), damit das Schwert keinen Text verdeckt.
- 20 statt 21 Worte je Zeile (304 statt 310 Pixel) sparen über 1200 Bustakte je Bild.

## Speicher

- **Chip-RAM:** zwei Figurenpuffer, zwei Copperlisten, Hintergrund (jede Zeile eigene Breite), alle Bilder von Jorun, Klang; rund 7 KB frei
- **Erweiterung:** Programm, Gegnerbilder des Levels und Ladepuffer; je Gegner werden zwei Bilder ins Chip-RAM vorausgeladen
- **Diskette:** 698 KB belegt. Jedes Level wird gepackt nachgeladen (eigener LZ-Packer), rund 10 s bei Originaltempo

## Selbst bauen

Nötig sind Windows, Python 3 und [vasm](http://sun.hasenbraten.de/vasm/) (`vasmm68k_mot.exe` nach `tools/vasm/`).
Der erste Bau rendert alle Figuren und dauert ein bis zwei Minuten. Die Testskripte erwarten `winuae64.exe` in `tools/winuae/`.

```
pip install -r requirements.txt
python build.py
```

- `src/`: `main.s` Hauptschleife und Interrupts, `draw.i` Copper, Scrolling, Blitter, Sprites, `game.i` Spielregeln, `level.i` Level laden und entpacken, `sound.i`, `input.i`, `loader.i`, `boot.s`
- `gfx/`: `sdf.py` 3D-Renderer und `figures.py`, `figures2.py` Figurenmodelle, `stage.py`, `stage2.py` Bühnen, `sound.py` Klang und Lieder, `pack.py` Packer, `assets.py` Umwandlung ins Amiga-Format
- `build.py prof`: baut Messpunkte ein; danach immer ohne `prof` neu bauen
- `tools/hoerprobe.py`: rechnet das Lied von Level 1 als WAV; `tools/t7.py` prüft Melodiekanal und Rasterzeit
- `tools/t2.py`, `t3.py`, `t4.py`: Kampfabschnitt messen, Blitter-Aufträge auslesen, ganzes Level durchspielen
- `tools/t8.py <Level> <Welle> <Sekunden> <Bildname>` misst eine Kampfwelle, `t9.py <Level>` Endgegner und Levelwechsel, `t10.py` die Ladezeiten

## Nicht geprüft

Echter Amiga 500, Original-Kickstart (getestet mit dem freien AROS-ROM), echter Joystick.
Schwierigkeitsgrad: laut Spieltest eher leicht, Ankermann schwerer; für Level 1 so gewollt. Level 2 und 3 hat noch kein Mensch durchgespielt.

## Lizenz

[MIT](LICENSE)
