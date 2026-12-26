# Azalea · the Evil Ogre’s last words

[Paired emulator captures](../work/azalea/paired/index.html) · [Measurements](../work/azalea/paired/results.json) · [Builder](../tools/azalea.py) · [Replay checks](../tools/azalea_check.py)

This private 8 MiB emulator trial builds on Orchid. The cartridge SHA-256 is `41f0348c7daaf9ccb965db286b0f543cc15425ac01693bf972087b796b1ea197`. It adds one battle message. The field dialogue count stays at 601 Steam records across 219 scripts.

## Live name and timing

Steam’s local final_battle record 1 begins with the last attacker token. The SFC pointer at FD:9864 selects FD:9B3C. The battle script resolves the name through the native player lookup at C2:0582. Party members use the FD:1480 table. The protagonist uses the current eight bytes at 7E:F300.

The [reader](../asm/azalea.asm) hooks FE:B6F8 after the native glyph and before the normal text wait. It checks the battle caller at C2:D1DC, the source, nested call path and window width. The observed bank and slot select a Steam name or the saved English spelling. Unrecognized name data falls through to native behavior. The builder checks eight default slots, the Bold tables and the English keyboard. The combat tests exercise three of these actors.

The reader restores the original background, then uses the battle header’s Bold mask routine. The second line uses ten precomputed stages. The first attempt redrew the whole sentence each step and missed the return timing. Another version left fragments of the old first glyph in the two inner columns of the left border tile. The final transfer starts one tile earlier and still copies 288 bytes per half. Tests compare the entire name buffer against the blank panel with the expected letters added.

## Evidence and limits

| Route | Frames from power-on | First and last changed video samples | Outcome |
| --- | ---: | --- | --- |
| Katarina | 30,977 | 29,640–29,777 | B45 victory, then B59 reunion |
| Khalid | 76,480 | 71,185–71,322 | B69 palace exit |
| Pidona | 34,700 | No changed scheduled captures | 882 |

Mikhail landed the last hit in both victories. The game gives his completed name a 60-frame pause before the second line appears. The whole reply remains visible for 65 frames. The two observers use different counters. Katarina’s video samples use the zero-based input tick, one less than the corresponding numbered screenshot. Khalid’s recorder numbers images starting at one.

Seven paired checkpoint tests set the attacker pointer at 29,638 to Mikhail, Khalid or Katarina. Four of these also supply an English player name. Each pair uses identical inputs and the same starting checkpoint on both builds. The screen comparison covers 8,449 Katarina images, 11,137 Khalid images and 1,344 assisted images. The default and retyped Katarina screenshots match exactly at 29,730.

Katarina’s RAM differs for 270 samples in the name and sentence tiles, interrupt state and stack. The two runs agree again at 29,910. In Khalid’s route 5,256 field samples have different RAM hashes. Fourteen turn samples differ in the saved stack word. The later address checkpoint also differs internally. At the end only stack and saved interrupt bytes differ in work RAM. Party data, RNG readings, field outcomes and captured images outside the window agree. These measurements do not establish cycle identity, coverage of every possible party or console compatibility.

## Reproduction

Run from the project root with the local ROM, Steam database, Orchid evidence, WLA and Snes9x installed.

```sh
python3 -B -m tools.azalea_check
python3 -B -m unittest tests.test_azalea tests.test_orchid tests.test_cumin_progress
```

To record fresh evidence use an unused directory.

```python
from tools import azalea_run as run, azalea_check as checks
folder = run.a.ROOT / 'repeat'
run.cold(folder)
run.probes(folder)
results = checks.verify(folder, export=True)
```
