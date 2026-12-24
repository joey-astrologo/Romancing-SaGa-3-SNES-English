# Expanded English preview

[ROM](../build/preview-expanded/RS3-English-Expanded.sfc) · [IPS](../build/preview-expanded/RS3-JP-v1.1-to-English-Expanded.ips) · [Side-by-side screenshots](../work/preview-expanded.html) · [Battle GIFs](../work/battle-gifs.html) · [Inventory](../work/inventory-reviewed.html)

This build adds BLIND and 14 reviewed inventory labels to [English Plus](preview-plus.md). It keeps the same dialogue in 52 events and the same Bold font. Menus, descriptions, battle commands and most dialogue still contain Japanese.

Open the SFC directly or apply the IPS once to a clean, headerless Japanese Rev 1 ROM. Keep a separate save file for this preview. The IPS includes the earlier translations. The [existing play instructions](preview-plus.md#try-the-build) cover Katarina’s equipment and Julian’s opening. Item 167 appears in the [last row of the 160–167 inventory comparison](../work/inventory-reviewed.html#items-160). The gallery supplies test stacks so you can inspect the item without obtaining it in play.

## Item names

The inventory sweep covers **246 named items and nine placeholders**. All 255 rows now use English lettering. The game uses FF to mark an empty inventory slot. Battle code also reads the record at FF, so we retained the original name bytes throughout the ROM.

The original 241 source matches remain unchanged. See [the item review](item-review.md) and [shop captures](../work/item-fields.html) for the evidence. The [review](../tools/item_review.py) checks the remaining records against their Japanese names, the two remaster sources and the original equipment data. The earlier English patch provides a separate visual cross-check.

| Decimal ID | English | Reason |
|---|---|---|
| 64 | Therian Spear | The original record is a spear. The archive matches its Japanese name and both English sources agree. |
| 147 | Raw Leather | The original ローレザー and earlier English equipment label support this reading. The Unity entry says “Four Leather.” |
| 167 | Mystery Suit | Both Japanese sources match なぞのスーツ. Unity supplies the English name. |
| 172 | Worn Cloth | Unity agrees with the original Japanese and the earlier English patch. |
| 194 | Shoes | The original シューズ and equipment category support Shoes. The Unity entry says “Three Juice.” |
| 238, 246–253 | Item EE, Item F6–FD | The Japanese labels spell out the hexadecimal IDs. Four of these records have different content in the remaster. |

The 244 distinct labels share 833 strips. Their table, strip index and tiles occupy 21,392 bytes. The same 138-byte item routine and three-byte call from Plus draw them. To keep each strip in one ROM bank, the first part now occupies file offsets `04CF60–04FFFF` and the second `05FC00–05FF6F`. The index occupies `2EE000–2EFE7F`. Mesen watches these areas and their aliases on nine opening paths.

## Battle graphics

MISS and STUN still share the S. The three [BLIND records](popup-status.md) retain the Japanese compressed lengths. The original combat code determines when to display the word and moves each sprite. [Watch the close-up](../work/battle-gifs/blind.gif).

For the two opening captures, the controller brings both games to the same battle frame. Each game saves its own temporary checkpoint. The Eye Gouge test then substitutes the queued attack, leaving the actor, target, status chance and damage calculation to the game. Both sides deal 29 damage and display the label for 31 sprite frames. The checks cover all 202 opening snapshots and a second pass over 122 paired snapshots, including the third BLIND tile beyond the first 4 KiB of sprite memory.

## Additional emulator checks

- The [shop comparison](../work/item-fields.html) supplies shop 2 and a test inventory. Prices, icons and balances match across six pairs of screens. The test stops at the offer. Battle command fields use a separate reader and include a 50-pixel window that would clip Longsword.
- The [evasion and status tests](../work/popup-outcomes.html) distinguish the sidestep after a successful evasion, the lightbulb when learning it, and the different colors of the stars for paralysis and confusion. These are controlled tests of individual skills.
- [Two post-battle replies](../work/post-combat-review.html) appear after the combat engine determines victory. The test supplies a trained Katarina and selects attacks by controller. Both untrained controls lose and skip the replies. The fights use assisted entrances, including a substitute room for event 6E6.

## Reproduction

Use [the regression setup](regression.md#run-locally). These commands run the offline tests and the full expanded preview matrix.

```sh
python3 -m unittest discover -s tests -v
python3 -m tools.plus_check --expanded --jobs 6 --preview
```

The checker prints a directory under `work/`. To recheck existing evidence, run `python3 -m tools.plus_check --expanded --recheck "<run directory>"`. Add `--preview` to export the verified files. On macOS the optional command `swift tools/battle_gifs.swift "<run directory>"` regenerates all four GIFs from the captured PNGs. The close-ups retain every recorded tick at quarter speed. The full-screen excerpts use every other tick at normal speed.

The [Plus regression matrix](preview-plus.md#reproduce-the-checks) still applies. The first expanded comparison reused earlier Japanese and pilot captures where the fixtures were unchanged. It ran all English routes on the expanded cartridge. New captures include the pilot storage checks, both opening battles, private saves and reloads. Other save slots, long playthroughs and physical hardware remain untested.

| File | SHA-256 |
|---|---|
| Japanese Rev 1 | `3efa91f18cc6cd012bc213ff421813c113df51e62f68180cc54c782f21616897` |
| Expanded SFC | `a0c31d71c1020593b6f5bda9ac366213795607c98b9e3c7ef77567a5a9ef4edc` |
| Expanded IPS | `3c931d51e1ef3e3fe132cc49b6b8f5200f01c2dc3f72f12b683b47a0e0405183` |
