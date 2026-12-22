# Battle graphics inventory

The [gameplay guide supplied in resources](https://romancing-saga-3.blogspot.com/p/rs3-gameplay.html#buff) calls out the brief Japanese labels for a missed attack and a stun. Its status section also lists other ailments and changes to the status portrait. The guide supplies leads. The evidence below comes from our local Japanese Rev 1 ROM, remaster strings, Mesen video RAM and rendered frames.

| Remaster system ID | Japanese | English | Evidence in the original SFC game |
|---:|---|---|---|
| 315 | ミス | Miss | Seen on a party member in the opening fight. Two 8×8 tiles. |
| 316 | かいひ | Evade | Remaster lead. Check a successful evasion. |
| 317 | スタン | Stun | Seen near the center of the same fight. Three 8×8 tiles. |
| 318 | くらやみ | Blind | Remaster lead. Check the application and subsequent turns. |
| 319 | こんらん | Confuse | Remaster lead. Distinguish the icon, battle message and any popup. |

The ordinary Japanese name encoding also contains スタン at file offset 3DFA64. The on-screen effect has its own graphics. Editing that text alone would leave this popup unchanged.

## Tile records

The first column uses hexadecimal file offsets in the unheadered 4 MiB ROM. Video memory addresses are **byte offsets** in the Mesen SNES video RAM space during each popup.

| Record | VRAM | Tile | Usage |
|---|---|---|---|
| 22F89A–22F950, step 1A | 8820–89E0, step 40 | 0 through 7 | Damage |
| 22F98A–22F9A4, step 1A | 8C20–8C60, step 40 | 8 and 9 | Damage |
| 22F9BE | 8CA0 | ミ | Miss, first |
| 22F9D8 | 8CE0 | ス | Miss, second and Stun, first |
| 22F9F2 | 8D20 | タ | Stun, second |
| 22FA0C | 8D60 | ン | Stun, third |
| 22FA26 | 8DA0 | Other glyph | Usage unverified |

Each listed record starts with 00 18 followed by three eight-byte planes. Interleave the first two planes by row and pair the third with zeros to obtain a 32-byte SNES sprite tile. The two rows of records have a gap after digit 7. Adjacent compressed data may use a different format. The 2,048 bytes at 26F200–26F9FF also match the block at VRAM 8000–87FF, which includes status icons. Individual icon triggers remain to be identified.

The [battle checker](../tools/battle.py) verifies every listed record against live VRAM twice. It checks all opaque pixels in the settled labels, including their black outlines, with the observed grayscale palette. At least two consecutive samples eight frames apart must agree. Each effect has a separate reference digest. The test keeps the full screenshots and a list of matching frames in the run folder.

| Effect | Screen position | Verified frames in the Japanese replay |
|---|---|---|
| Stun | (160, 144) | 11064, 11072, 11080 |
| Miss | (228, 160) | 12744, 12752, 12760 |

These coordinates apply to 256×224 screenshots from this encounter. Other attacks can place the effect elsewhere. The sprite area is reused during combat, so an arbitrary frame can contain unrelated graphics.

## English implementation checks

1. Trace the sprite index sequence, horizontal spacing and animation of both effects. The shared ス means the two English designs must be tested together. Preserve damage digits, the other glyph and status sprites.
2. Test readability against bright and dark backgrounds. Check the rightmost party position for clipping. Compare every settled frame and the timing of the first and final appearance.
3. Test missed attacks on both sides, debuffs with and without damage, and Stun on party and enemy targets. Check action order and recovery against the Japanese baseline.
4. Inspect the other three leads above, then death, petrification, paralysis, sleep, poison and confusion variants. Record icons separately from translatable text. Include battle rewards, HP and LP changes, army battles and business screens in the wider graphics audit.
