# Battle graphics inventory

The [gameplay guide supplied in resources](https://romancing-saga-3.blogspot.com/p/rs3-gameplay.html#buff) calls out the brief Japanese labels for a missed attack and a stun. Its status section also lists other ailments and changes to the status portrait. The guide supplies leads. The evidence below comes from our local Japanese Rev 1 ROM, remaster strings, Mesen video RAM and rendered frames.

| Remaster system ID | Japanese | English | Evidence in the original SFC game |
|---:|---|---|---|
| 315 | ミス | Miss | Seen on a party member in the opening fight. Two 8×8 tiles. |
| 316 | かいひ | Evade | Feint evasion sidesteps without a word, both equipped and newly learned. Artful Slash sets 40 for its decoy Miss. |
| 317 | スタン | Stun | Seen near the center of the same fight. Three 8×8 tiles. |
| 318 | くらやみ | Blind | Eye Gouge displayed ダーク after damage in a controlled skill test. |
| 319 | こんらん | Confuse | Mesmerize shows red stars at all three levels. Id Break shows damage without a separate word. |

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
| 22FA26 | 8DA0 | ダ | Blind, first |
| 22FA40 | 8DE0 | ー | Blind, second |
| 22F773 | 91E0 | ク | Blind, third |

Records through 22FA26 start with 00 18 followed by three eight-byte planes. The mark at 22FA40 has the same prefix, then zero runs within the three planes. Interleave the first two planes by row and pair the third with zeros to obtain a 32-byte SNES sprite tile. The two rows of records have a gap after digit 7. Adjacent compressed data may use a different format. The 2,048 bytes at 26F200–26F9FF also match the block at VRAM 8000–87FF, which includes status icons. The [icon tests](popup-outcomes.md) identify eleven top-left sprite IDs for Zs, lightbulbs, hearts and stars.

The [battle checker](../tools/battle.py) verifies the first 15 records against live VRAM twice. It checks all opaque pixels in the settled labels, including their black outlines, with the observed grayscale palette. At least two consecutive samples eight frames apart must agree. Each effect has a separate reference digest. The test keeps the full screenshots and a list of matching frames in the run folder.

| Effect | Screen position | Verified frames in the Japanese replay |
|---|---|---|
| Stun | (160, 144) | 11064, 11072, 11080 |
| Miss | (228, 160) | 12744, 12752, 12760 |

These coordinates apply to 256×224 screenshots from this encounter. Other attacks can place the effect elsewhere. The sprite area is reused during combat, so an arbitrary frame can contain unrelated graphics.

## Effect checklist

[Evasion and status icons](popup-outcomes.md) · [Compare combat screens](../work/popup-outcomes.html) · [Blind, Confuse and the two Miss paths](popup-status.md) · [See the skill tests](../work/popup-status.html) · [English artwork trial and CPU trace](popup-english.md) · [Compare the two replay captures](../work/popup-english.html)

Miss, Stun and Blind have confirmed text-bearing popup sprites. Keep a separate record of any icon, portrait, message window or popup for each effect. Remaster numbers below refer to the local `system` string category. They help select scenes to investigate. An ID alone cannot establish an SFC sprite or even confirm a corresponding SFC message.

| Effect or display | Evidence so far | Next check |
|---|---|---|
| Miss, 315 | Confirmed on both sides and twice simultaneously in the English trial | Other edge positions and light backgrounds |
| Stun, 317 | Confirmed, English trial verified near center | Other side, damage and no-damage cases, action order and recovery |
| Evade, 316 | Feint evasion sidesteps, equipped or learned. No word. Artful Slash uses Miss as a decoy | Other defensive skills and persistence of learning |
| Blind, 318 and status 309 | Confirmed ダーク, English trial verified after 29 damage | Other targets, subsequent turns and recovery |
| Confuse, 319 and status 307 | Mesmerize draws red stars on levels 1–3. Id Break shows 49 damage only, capped at 3 | Subsequent commands, portrait and recovery |
| Berserk, 305 | Status lead | Application and loss of command control |
| Charm, 306 | Gaze 92 produced a red heart and status 04 in 2286 | Verify altered targeting and recovery |
| Poison, 308 | Poisonous Mist set status 40 in 2286. Two other party members showed Miss | Recurring damage and recovery |
| Sleep, 310 | Hypnosis displayed Zs | Waking and recovery |
| Paralysis, 311 | Blunt Strike displayed yellow stars | Subsequent commands and recovery |
| Death or incapacitation | Reaper’s Scythe produced a fallen pose | Zero HP, LP loss and revival |
| Petrification | Gaze 94 turned the character to stone | Portrait, action state and recovery |
| Damage and recovery numbers | Digits 0–9 verified in VRAM | Damage, healing, HP and LP changes on both sides |
| Other status graphics | 11 of 16 top-left sprite IDs identified | Check IDs 26, 28, 2A, 2C and 2E and any lettering in buffs or debuffs |

Track the following surrounding screens separately to avoid mixing their coverage with popup counts.

- [ ] First and last strike, broken formation, surprise attacks, enemy initiative and party defeat (282–283, 295–299).
- [ ] HP, SP, MP and skill gains, loot, money, technique and evasion mastery (325–343).
- [ ] Ordinary and final battle messages, action names, costs, targeting and skill help.
- [ ] Army battle commands, formations and outcomes, plus business graphics and high-resolution displays.

## English implementation checks

1. [Traced the sprite index sequence, horizontal spacing and animation](popup-oam.md) of both effects. The shared ス means the two English designs must be tested together. Preserve damage digits, the other glyph and status sprites.
2. Test readability against bright and dark backgrounds. Check the rightmost party position for clipping. Compare every settled frame and the timing of the first and final appearance.
3. Extend the tested misses and debuffs to additional target positions. Check Stun on party and enemy targets. Check action order and recovery against the Japanese baseline.
4. Follow up the remaining skills, portraits and recovery cases in the checklist. Record icons separately from translatable text. Include battle rewards, HP and LP changes, army battles and business screens in the wider graphics audit.
