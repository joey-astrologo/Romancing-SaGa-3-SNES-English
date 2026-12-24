# Item use and cancellation

These are private cold-boot comparisons of Elm `05774d11` and the two combined cartridges from `inventory_heading.JOINED`. They test player input after assisted setup. The item help remains exactly as supplied by Steam, with line wrapping. The English potion descriptions omit the in-battle qualification that appears in Japanese. This is important when interpreting the field menu.

## Field inventory

At frame 7800 the fixture loads two each of Balm, Panacea, Skill Salts and Faerie Stone, sets the HP word at `7E:F014` to 60 and SP to 1. The bag displays the maximum HP of 145. The test never treats this artificial HP deficit as an ordinary field condition.

* `C5:780E` rejects IDs below `$E0` before consulting bit 7 of the record at `FE:9738 + 2 × (ID − $E0)`. The usable IDs here are `E0–ED` and `EF`. Both Balm and Panacea return zero at `C5:73D9` and take the reject path, with no item use or HP change.
* Skill Salts reach targeting twice. B returns 2 at `C5:78B4` on frame 9181. A returns 1 at frame 9481. Only the second attempt reaches `C5:745F`. SP climbs from 1 to 26 during frames 9503–9578. The count falls from two to one at 9604.
* The player returns to Panacea, arms and cancels, then closes the inventory. The three-row help changes height at `7E:57B7` from `$18` to `$28` only during frames 8552–8911 and 9782–10050 in the end-of-frame samples. The hide path changes it back to `$18` between `C5:69E5` and `C5:69EB` on frame 10050. B returns to the field. Down moves the hero eight pixels on frames 10292–10299.
* Each menu variant is compared to Elm over 2,641 frames, including clock words, RNG, position, health, SP, quantity, panel and cursor state. The height is validated separately. All 79 sampled 1,280-byte party and bag records must match. Nine settled menu images check the header and every help glyph. Comparisons omit the changed panels and only previously observed portrait poses. The returned room screenshot excludes a 6 × 7 torch animation. The target sheet retains Japanese stat labels.

## Equipped battle items

The second fixture redirects event 406 to Gwayne (6E6) and prepares Katarina at the encounter opcode, before combat starts. It equips two doses of the same potion and armor, sets max HP to 999 and modifies one stat. The game initializes combat HP to 999. The fixture never writes to combat HP or equipment during combat.

A opens targeting, B returns to the command, then A selects the same item again and A confirms. The first dose is spent at full HP. After Gwayne inflicts damage, Right selects the other equipped dose from Punch. A selects and confirms. The following command list returns to Punch.

| Dose | Damaged HP | Second slot cleared | Recovery | Result |
| --- | --- | --- | --- | --- |
| Balm | 664, then 400 | 9607 | 9650 | 500 HP |
| Panacea | 663, then 389 | 9610 | 9653 | 589 HP |

The first equipped slot is cleared on frame 8662 in both cases. The checks use `7E:2294` for battle HP, `7E:22C7–22C8` for equipped battle slots, and the separate backing item bytes at `7E:F047–F048`. They compare 2,049 samples and 68 complete 128-byte actor records per battle with Elm. Eight settled frames per battle have exact pixel checks, including both targeting sequences, cancellation, HP and the resumed command. Command names are still Japanese for these potions.

These checks end in combat. They cover neither inventory write-back after a victory nor status cures. The fixture has no poisoned or petrified actor.

## Replay

Use the local Elm and joined images in `work/elm-tests/trial.sfc` and `work/elm-banner/join/{Inventory,Items}/test.sfc`. Checksums are mandatory. Each capture starts with blank SRAM. Recheck saved captures and write the gallery with `python3 -B -m tools.item_help_use`. For a fresh capture set, use a new folder.

```python
from tools import item_help_use as t

root = t.ROOT.parent / "fresh"
t.replay(root)
t.gallery(root, t.verify(root))
```

Run `python3 -B -m unittest tests.test_item_help_use` for guard tests and optional replay validation when all nine local recordings exist. The driver is `tests/mesen/item_help_use.lua`.
