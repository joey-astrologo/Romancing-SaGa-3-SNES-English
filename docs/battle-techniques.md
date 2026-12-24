# First battle techniques and Hunting Bow

[Compare the command panels](../work/battle-techniques.html) · [Original weapon work](battle-weapons.md) · [Tomahawk replay](skill-help.md)

The opening battle now has English weapon and technique names on all five observed command panels. The change covers the command list only. The spoken attack name, character names and separate help window still use the Japanese text. Only Tomahawk was selected and used in this test.

| Command | Source | Observed user | Bold width including outline | Ink pixels |
|---|---|---|---|---|
| Parry | FD:2856 | Khalid and Julian | 31 px | 146 |
| Artful Slash | FD:286A | Khalid | 65 px | 314 |
| Demilune | FD:28EC | Khalid | 47 px | 247 |
| Tomahawk | FD:29F0 | Ellen | 55 px | 269 |
| Hunting Bow | FD:0498 | Sarah and Thomas | 64 px | 344 |

All four techniques have matching Japanese names in the remaster and SFC records. The trial uses their remaster English names and the reviewed inventory entry for Hunting Bow. The bow normally needs 67 pixels. Its panel offers 66, including 64 pixels aligned with the other labels. Reducing the gap between Hunting and Bow from five blank columns to two preserves every glyph pixel in the original frame.

## Timing and scope

The [assembly](../asm/battle_techniques.asm) adds two calls around the existing weapon renderer, at C2:380B and C2:3813. Label dispatch checks the item or technique record, field size, panel width and row origin. Only the observed positions are supported. Other positions keep the original drawing. The code and tiles occupy parts of FF:E600–EE1F. Neither the common font nor the source names change.

A first trial drew three full Japanese technique rows under Khamsin and then replaced them. Demilune finished a tick late on each turn. The revised code skips one single-byte glyph during temporary staging of that row, after the original width measurement. It restores the source pointer and replaces the complete visible row before transfer. The original width, draw start and draw completion now agree at all 18 observed rows. This establishes replay timing on the tested panels. It does not establish cycle equality.

## Verification

The [Mesen observer](../tests/mesen/battle_techniques.lua) records 54 timing samples and saves each row's entire 1 KiB staging region before and after drawing. The [checker](../tools/battle_techniques.py) compares every trial buffer with the expected two tile strips and the unchanged bytes around them. It checks both foreground and outline pixels for all eight English labels on seven screens, then compares the remaining opaque menu pixels with the Menus preview. These include the actor, borders and WP. It checks the cursor row whenever the glove is visible.

Both runs use the same reset fixture, blank save RAM and controller sequence. The nine combat samples through tick 12360 agree with Japanese Rev 1. The displayed cost changes from 0/10 to 1/10 when Ellen selects Tomahawk. The initial wolf and selected fairy match the target references. Ellen spends one WP and the fairy drops from 88 HP to 7. The call and 81-damage frames match the original, as does the axe sprite in flight. The next turn shows 1/9. Other techniques, party configurations and later battles still need play checks.

Run `python3 -B -m tools.battle_techniques` for the standalone trial against frozen Menus. Run `python3 -B -m unittest tests.test_battle_techniques` for [offline tests](../tests/test_battle_techniques.py). The combined preview can call `run(root, baseline, image)` to record a fresh pair or `verify(root, image)` to recheck the saved evidence against both cartridge hashes. The standalone trial has SHA-256 `428df26c2268b2da204f354550e5efc143aacb7a6016bddf9973c79efb7f8a79`.
