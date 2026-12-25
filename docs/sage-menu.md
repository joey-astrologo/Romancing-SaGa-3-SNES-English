# Warehouse labels and item transfers

[Aligned Sage comparison](../work/sage/aligned/warehouse/index.html) · [Measurements](../work/sage/aligned/warehouse/checks.json) · [Earlier timed Sage comparison](../work/sage/timed/warehouse/index.html) · [Isolated comparison](../work/sage-menu/paired/index.html) · [Overlay and verifier](../tools/sage_menu.py) · [Graphics loader](../asm/sage_menu.asm) · [Mesen driver](../tests/mesen/sage_menu.lua) · [Tests](../tests/test_sage_menu.py)

The high-resolution Warehouse is a separate menu from the field Inventory and the regular shop. Its two list headings, Store and Retrieve commands, page labels and lower item statistics were still Japanese on aligned Thyme. The overlay uses four exact matches from the local Steam system table. The English Page and stat labels come from the same readers and artwork as the [existing list pages](shop-join.md) and [Inventory](../tools/item_stats.py).

| Steam system ID | SFC text | English | Bold advance | Allocation |
| --- | --- | --- | ---: | ---: |
| 870 | 倉庫 | Warehouse | 57 px | 64 px |
| 880 | 持ち物 | Inventory | 52 px | 64 px |
| 872 | 預ける | Store | 30 px | 32 px |
| 873 | 引き出す | Retrieve | 46 px | 48 px |

Both title ribbons now use four middle sprite pairs. They retain the native endcaps. The original left title used two cells and the right used three. Store and Retrieve each need one fewer cell than the corresponding Japanese command. The new arrangement also uses one formerly spare cell. Both headings fit beside [the independent page counters](../work/sage/aligned/warehouse/many/trial/1335.png). No name is shortened. The amount, stat and page numerals on this menu retain their native spacing.

## Scope and addresses

The only changed original instructions are in the Warehouse entry and command drawing at C5:9E53–9F10. The C5:3000 dispatch for mode 7 enters C5:9DE8. C5:9E53 now calls the existing C5:2E00 stat reader. It uses the original 24-cell request and the Inventory label table. For example, taking Leather Armor out of storage changes the selection to Silk Shirt with its own physical and magic defense. The shift back to a weapon after storing Faerie Stone displays Wpn ATK.

C5:9E73 calls the loader at 65:F000. It copies 1,024 bytes at 65:F600–F9FF into the same 7E:2B28 queue. The existing upload now begins at VRAM word 2190, three cells earlier than the original 21F0. These three cells are the Page masks from the existing English display. Both headings and the two action labels follow them. The overlay checks both source ranges against the untouched Japanese mirror, rejects new direct references and stays below the earlier wallet allocation at 65:FCDD. The emulator observes reads of the new ranges and requires every mask byte in order and only from the new copy instruction. This does not prove that untested indirect readers cannot exist.

After closing the Warehouse, the game reuses the title graphics region. The English stat cells at VRAM bytes 79C0–7FBF can remain in the hidden graphics. In the Store route, a separate native item-help transfer starting at 6BE0 also includes six unused cells from the end of the same stat staging buffer. The shorter help for Greatsword repaints two. The cancel route clears all six. The verifier reconstructs these bytes from the stat source and checks that the affected trailing cells have no visible reference on the measured Warehouse map. It compares every byte of VRAM, including these inactive areas.

## Paired evidence

The six Mesen pairs start from the same controller save with Katarina and Souffle. The driver temporarily requests the Warehouse on the first field menu call with mode 7 and argument 0. The game executes its own Warehouse code. The second field menu opens normally. The test does not demonstrate an unassisted journey to a warehouse NPC. All changes to the test stocks stay within the emulator session.

| Route | Observed outcome |
| --- | --- |
| Store | One Faerie Stone leaves the bag at the first successful deposit. Its stored quantity increases from zero to one. Greatsword and Balm move up one row. |
| Retrieve | One Leather Armor moves from storage to the fourth bag slot. The original stack falls from one to zero. [Ordinary Inventory](../work/sage/aligned/warehouse/withdraw/trial/2235.png) shows the armor. |
| Cancel | Select a bag item, back out of the transfer and leave. Both lists retain their items. |
| Many | Supply 18 stored items and 16 bag items. Move through three Warehouse pages and both Inventory pages in both directions. |
| Shields | Supply two shields. Open the selection, cancel, and return through the field menu. |
| Empty | Clear the stored items. Trying Retrieve leaves Inventory unchanged. |

On the two assisted runs with large stacks, the **control and trial both reduce the supplied Warehouse quantities above nine to nine** during setup. The test checks that behavior on the measured items. It does not establish a limit for every item type or change the game's limit. The right-hand Inventory remains a separate list and shows two-digit counts.

Each comparison checked 11,631 game-state samples, 10,716 calls, 21,736 brightness writes, 157 complete VRAM, sprite RAM, palette and party/inventory samples, 37 Warehouse screenshots and 48 exit or subsequent menu screenshots. The last field sample checks game and graphics memory only. The item movement code, input frames and calls match. The single changed graphics request per route ends at scanline 236 instead of 233 while brightness is 1, inside vertical blank. The largest sampled subframe difference is 4,698 master clocks. No active-display transition changed. The item counts, order and deposited and retrieved indices are checked independently of the paired comparison.

The verifier matches actual foreground pixels against both rows of each tile, checks the complete banner artwork and compares the rest of the Warehouse picture, including adjacent item names. The standalone shield fixture needed an independent 13-frame capture around tick 1230 to match the secondary blinking hand. After returning to the field, screenshots can show another pose of an animated character. The verifier uses a common matching whole frame within four ticks and records the offset. On timed Sage it required three repeated windows of nine frames each for shields and empty storage. All 27 repeated VRAM, sprite and palette samples matched after accounting for the same stat cells. Both primary records and their repeats must match their own full traces and nominal game data. The repeated field test can pair a primary frame with the other side's repeated frame at the same tick. No cursor or sprite rectangle is masked.

On aligned Sage, three 13-frame windows verified the blinking cursor. The paired sprite RAM alternates each tick, but Mesen sometimes returned the same screenshot throughout the window. Additional control captures supplied the missing poses, after comparison of the complete traces, VRAM, sprite RAM, palettes, items and parties against the first control recordings. The earlier captures remain under `phase-previous` and `repeat`. The primary screenshots were retained in every case. For Retrieve at 1230 and Cancel at 1125 the matching control pose was five ticks earlier. For Store at 1125 it was the same tick. All three primary control pictures matched the repeated English side at the same tick. One extra nine-frame field capture verified the shield case at 2475. These 48 samples are in addition to the 157 primary memory samples.

| Check | Control SHA-256 | Candidate SHA-256 |
| --- | --- | --- |
| Standalone | `e0aae4a2dfa3778fe54106355993be1b7f7309f137f3603bec54ee16553b3610` | `c813e6ee7fe71c25025647a823ce30da003391da447559f1ce2a89acdcd4a385` |
| Aligned Sage | `d61969cf988e8876edff2b3622df9c1c33ddd8e7a592275ade2dede9e8d1b214` | `ab79bde180049ab0ec4b70f2520f5a80ca83e8a42b8c61bfcc824d38cf5af3e1` |
| Timed Sage | `f194dfb7c7a3de8d5ece3604cd71ce23cccdce1559d1d8d10195b0a505998ef7` | `b4da37d72c02ae6f1d7b7c0faa0833f6ad37a56e2db6e258e98da96ad900a111` |

Every primary trace on each side of both timed and aligned Sage matches its standalone counterpart byte for byte. The earlier combined study remains separate. These tests cover Mesen. The spell shop in mode 6 has separate Japanese labels and prices, outside this change.

## Reproduction

Use the local source ROM, Steam database, controller save, WLA-DX and Mesen. For a fresh standalone run choose an unused directory. Extra repetitions for animation are only necessary if a primary frame has no matching pose. Pass the affected modes to the second replay. The example shows the routes used on the earlier timed image.

```python
from tools import sage_menu as m
control = m.base()
image = m.apply(control)
folder = m.ROOT / "repeat"
m.replay(folder, control, image)
m.replay(folder / "phase", control, image, modes=("shields", "empty"))
report = m.gallery(folder, control, image)
```

To recheck aligned Sage without recording or writing files, use the exact combined and no-menu pair.

```python
from tools import sage
report = sage.menu.verify(sage.FINAL / "warehouse", sage.read("no_menu"), sage.read())
```

Run `python3 -B -m unittest discover -s tests -p 'test_sage_menu.py'` to verify the three sets of recordings, the source labels, collision guards, transfers and canceled item movement.
