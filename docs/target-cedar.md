# Gwayne and the Abyssal Naga

[Compare the targets](../work/cedar-preview.html#bosses) · [Command list](battle-cedar.md) · [Draw routine](../asm/target_cedar.asm) · [Builder and verifier](../tools/target_cedar.py)

Katarina’s two assisted encounters exercise the target panel after she chooses Doppelslasher. The test equipment, stats and encounter setup exist only in the [emulator fixture](../tests/mesen/cedar-boss.lua). The game still chooses actions, applies damage and enters the victory dialogue.

| Target | SFC slot | SNES address | Japanese | Bold width | Usable field | Draw frames |
| --- | ---: | --- | --- | ---: | ---: | --- |
| [Gwayne](../work/cedar1/boss/menus6E6/target.png) | 143 | FD:0EF8 | グゥエイン | 41 px | 80 px | 8344, 9094, 9844, 10594 |
| [Abyssal Naga](../work/cedar1/boss/menusA16/target.png) | 262 | FD:12B0 | アビスナーガ | 72 px | 88 px | 9193, 10123, 10903, 11773 |

Two enemy records match Gwayne. The trace selected slot 143. Slot 258 remains untouched until a route demonstrates where it appears. The builder checks each observed source against the Japanese ROM and both remaster strings, leaving the game’s eight-byte records in place.

## Protecting the border

The call at C2:44DB goes to EA:4D80, which runs [Grove’s renderer](target-grove.md) first. The new routine checks bank FD, the record address, the panel position 0105 and the measured cell count. Other names keep the previous result. For a match it copies two strips into video staging memory at 7E:8430 and 7E:8630.

Gwayne uses five cells and a left edge, 176 bytes per strip at EA:4E60. The six-cell Naga panel has an eight-pixel right border inside its last cell. Copying the full six cells would overwrite that border. Each strip at E1:FE20 therefore stops after 192 bytes, including the left edge.

## Comparing the recordings

Each of eight draws must start on the listed frame and return on the next. Compare all 1,024 input and output bytes against Grove, substituting just the two strips in the expected output and checking both right edges. Check the visible letter shapes and outlines, including 211 white pixels for Gwayne and 372 for Abyssal Naga. Every pixel outside the label must match Grove.

The [combined replay](../tools/cedar_preview.py) also compares both full event logs with Grove and all 126 action and HP records with Japanese Rev 1. The earlier eleven Lobo and Faye draws still use the original two-turn comparison. Other enemy groups, targeting modes and hardware remain open.
