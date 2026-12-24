# Water of Life and Squall in battle

[Compare the two spell commands and bubbles](../work/combat-next/index.html) · [Extended forest outcomes](../work/combat-next/follow.json) · [Punctuation comparison](../work/combat-art/spacing.html) · [MP tile](combat-mp.md)

This private Pine and Radom experiment uses the full Steam names **Squall** and **Water of Life** for Thomas’s position in Julian’s opening. Both announcements leave three empty pixel columns before the game’s exclamation mark. The MP tile replaces JP without moving the cost, slash or available points. The trial SHA-256 is `eca4a0de55babb40b588142d0c4b5089240bf4941cc01f4b788c7b029b17341c`.

## Two checks in Mesen

Thomas selects Squall using ordinary controller input from power-on. The second replay starts from each cartridge’s own checkpoint at frame 10400. On frame 10516 the observer substitutes spell C0 at the FE:D6DF write to the temporary list at 7E:14E2. It changes no field spell slot. Water of Life is an assisted rendering and casting test. It establishes neither natural acquisition nor the amount restored to a wounded ally. The target starts at full health.

| Spell | SFC source | Steam record | Menu | Name draw | Cost | Victory |
| --- | --- | --- | ---: | ---: | --- | ---: |
| Squall | FD:2F36 · スコール | skills 192 | 10593 | 11181 | 1 of 6 | 12335 |
| Water of Life | FD:2F40 · 生命の水 | skills 193 | 10593 | 11559 | 1 of 6 | 12455 |

Each pair agrees on all 2,800 frames of actor, party and RNG samples. The original Water of Life command returns at 10572 and the spell punctuation returns at 11560 on both sides. The internal text timing differs. Water of Life finishes its name on scanline 221 instead of 208 before the punctuation. The healing result still occurs at 11890. The checker compares ink and outline masks against Bold. An early experiment left pieces of the first kanji at x30–31. The corrected command copies both complete 176-byte strips, including the left rail, and tests those pixels separately.

## Implementation

The [builder](../tools/combat_next.py) places Squall, Water of Life and their strips at 5B:5000–57B5. It retains the existing battle command and announcement entry points. The changed short command fallback handles Water of Life and delegates the rest to the prior [Squall prototype](combat-art.md). The MP artwork replaces five bytes of the existing shared label at FE:F9C0. No spell information, item logic or random-number routine is patched.

Water of Life uses 72 pixels in Bold. One extra native cell gives it an 80-pixel command field. The announcement grows from six to seven cells counting the two padding cells. It occupies x145–214. Native punctuation stays separate at x218. The [assembly](../asm/combat_next.asm) checks the original FD source and Thomas’s action record before widening these windows. The first filter uses the bits clear in both the old and new record pointers. The code then compares the complete pointers before selecting a path. It returns the existing Dragon Scale Blade and Doppelslasher records to their prior handlers.

Dropping the native command draw changed attack order. Retaining that draw and copying the English strips afterwards restored the original order. To keep the bubble transfer in the original frame, the trial draws the original edges, initializes ten interior units, stages just the final native character, restores its pointer and copies the English strips. The checker inspects both full 12 KiB buffers before and after the transfer.

## Existing boss commands

The sixth and seventh cells also matter for Katarina. The assisted [Gwayne](../work/combat-next/bosses/trial/menus6E6/speech.png) and [Abyssal Naga](../work/combat-next/bosses/trial/menusA16/speech.png) replays use the original Cedar inputs and loadouts with the expanded script pointers. Both Dragon Scale Blade command rows and all seven Doppelslasher announcements retain the exact timing and artwork. The original 126 action and HP updates, target logs, result and reply windows agree on both sides. No assistance occurs during the fights.

## Extended item replays

Eight independent Snes9x tests reuse the assisted item loadouts in `tools.item_forest`. The first battle, consumptions, drops, party, bag and B44 return frames match Pine with Radom in every case. The checker compares every recorded byte until inventory consumption appears in the field, then party, combat, commands, RNG, event and coordinates through the bag return. It accepts only two specific retired combat-record differences in that later comparison. The broader 4 KiB field block is monitored separately for timing and roaming changes.

| Item ID | Field return | First changed sample | First roaming change | Next battle load before | Next battle load after |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 14387 | 14324 | 14491 | — | — |
| 1 | 13696 | — | — | 15823 | 15823 |
| 2 | 13758 | 14900 | 14900 | 15571 | 15155 |
| 3 | 13517 | 14663 | 14663 | — | 14982 |
| 4 | 13486 | — | — | 15375 | 15375 |
| 5 | 12499 | 12604 | 12604 | 14186 | 14940 |
| 6 | 13577 | 13509 | 13677 | 15848 | 15358 |
| 7 | 13429 | — | — | 15318 | 15318 |

A dash means the event was absent within 2,570 follow-up frames. Item 0 temporarily differs at WRAM 228A–228B after combat. Item 6 first differs for one frame at D0C0, then one frame at 20A2–20A3. Its field fade is one tick ahead at 13652. The screenshot after return differs before opening the menu. All eight party, gear and bag shots agree. The next enemy encounter and formation can vary even with identical controller input.

## Recheck or reproduce

Use the local Pine with Radom cartridge, Japanese Rev 1, the private archive database, Pillow, WLA, Mesen and the project Snes9x core. The recordings are private. Use the existing `c.ROOT` for offline checks or create new evidence with these calls.

```python
from tools import combat_next as c

base = c.CART.read_bytes()
trial = c.apply(base)
root = c.ROOT.with_name("combat-next-repeat")
c.replay(root, base, trial)
print(c.gallery(root, base, trial))
c.bosses(root, base, trial)
print(c.verify_bosses(root, base, trial))
c.follow(root, trial)
print(c.verify_follow(root, trial))
```

Use `python3 -B -m unittest discover -s tests -p 'test_combat*.py'` for the focused tests. The separate `c.overlay(image)` helper checks the original source bytes at every touched location before applying these edits to a related expanded image.
