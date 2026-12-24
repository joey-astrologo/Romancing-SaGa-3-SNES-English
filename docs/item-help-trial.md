# Inventory descriptions and weapon skills

[Open the Mesen comparison](../work/item-help/index.html) · [Read the local source ledger](../work/item-help/report.json) · [Check the implementation](../tools/item_help_trial.py)

Juniper displays English item names. **All 30 items that request prose in the inventory still show Japanese.** They share 18 Japanese records. None of those descriptions was shortened into English. A separate weapon panel shows English labels such as Skill followed by a Japanese technique name. The inventory heading also remains in Japanese.

## Where the game gets its text

The inventory selects an item at `C5:6A9B`. Equipment enters at `C5:6AA6`. Both reach the same dispatch. The private [observer](../tests/mesen/item_help_menu.lua) records the selected ID, the source and width of each row at `C5:DDA0`, its destination and the panel height call. The checker reconstructs every Japanese row from the Rev 1 font and checks both blue-channel values under the translucent panel.

| Decimal item IDs | Native behavior |
| --- | --- |
| 0–7 | Eight battle items. `FE:95C3` maps each to a text record. |
| 8–223 | 216 generated weapon, shield and armor panels. These do not request a prose row. |
| 224–254 | `FE:9778` maps 22 items to prose. Nine placeholders have the FF sentinel. |
| 255 | Empty slot. A repeated Balm completes the last test page. |

For the 30 prose IDs the item name agrees across the supplied archive and Unity. Steam `item_help` uses the SFC item number plus one. The checker verifies both SFC tables, the word offsets at `FD:6000`, the exact Japanese bytes at `FD:6200` plus each offset and the actual row pointers. Shared records must yield identical rendered English. In particular, Barrier Stone and Tapir’s Teardrop share Japanese text. The archive places a line break after “barrier” for just one of them.

The archive contains 150 further nonblank entries for the 216 generated panels with consistent English item names. Their text is listed separately for review. They would require a new display decision. They do not count as 150 shortened translations. Shared item numbers with different identities and unconfirmed names are excluded.

## Private cartridge experiments

Both experiments start with the expanded pager candidate `05774d11`. The [prose trial](../asm/item_help_trial.asm) `2937f84c` renders 24 items from 14 distinct native records. Twenty match the archived text including line breaks. Faeries’ Harp, Barrier Stone, Card and Chocobo Card differ only in line breaks. The checker reverses those breaks and requires identical wording and punctuation. It keeps the original row count for each item, allowing 13 cells or 208 ink pixels per row. Quality Balm uses 206 pixels.

Six descriptions remain Japanese. Panacea and Depetrifier exceed the measured two-line allocation at the archive line breaks. Faerie Stone, Celestial Dust, Everfrost Crystal and Eraticator need a second line on a one-row panel. Eraticator’s Steam description also adds a claim about being effective while carried. Verify that behavior before final acceptance.

The prose hooks replace four bytes apiece at `C5:DD91` and `C5:DDA3`. They change the map width and transfer new 2bpp cells after the native draw. The parser still consumes the Japanese bytes and each subsequent row uses the new staging offset. A bank and offset lookup limits the overrides to the 20 measured source rows. The experiment leaves the skill pager entry, row count, HDMA height and automatic page timer alone. Prose occupies `5A:0000–29BF` including gaps.

The [direct weapon trial](../asm/item_help_fast.asm) `28bace80` includes those descriptions. At `C5:6C6A` it intercepts only the nine observed technique IDs. A full source pointer check protects against collisions in the low-byte index. Eight distinct names occupy `5A:29C0–3DBF` because both Final Strike records share a mask. The indexes occupy `5A:3DC0–3FBF`, with the helper in the earlier code gap. The builder checks the complete original `5A:0000–3FFF` mirror. Unobserved skills keep the native reader. No gameplay records or released files change.

The selected 14 weapons in this loadout request 15 skill rows. Staff of Vivacity requests two. Masquerade uses skill 104, Steam `skills:105`, **Alarm**. The checker verifies the native weapon record, the selected ten-byte skill record and the corresponding Steam name. Skill availability may differ after learning more techniques.

## Evidence and limits

The full controller route samples 259 screens each on Juniper `3614487c` and the direct trial. A second route samples 60 screens each on the expanded control and both trials. Katarina’s original equipment, including Balm, appears before any test bag injection on the second route. The driver then seeds eight stacks at a time in private replay memory. It uses the original controller routines for selection and redraw. It never writes English lettering.

Both paired comparisons match all 351 recorded events after excluding the bypassed native call itself. The 60 settled samples per side compare `7E:F000–F4FF`, `0914–0915` and `57AB–57B7`, including the party, inventory, clock, RNG and HDMA state. Differences outside the expected lettering are limited to approved walking poses. The checker covers every selected Japanese or English help row and the weapon skill masks. It cannot establish the absence of one-frame glitches, behavior after leaving the menu, mastery-dependent variants, interactions with every other user of the shared reader or hardware timing.

An earlier observer called the frame counter from CPU callbacks. This advanced its own input schedule and invalidated timing comparisons. All reported comparisons use fresh captures with the counter advanced only at end-of-frame. The earlier shared-reader variant has no reliable timing result.

To recheck local results run `python3 -B -m tools.item_help_trial` and `python3 -B -m unittest tests.test_item_help_trial`. To capture fresh data in a new directory, use the same private parents and installed Mesen and WLA-DX.

```python
from tools import item_help_trial as test
root = test.r.WORK/"item-help-repeat"
juniper = (test.r.WORK/"juniper2/test.sfc").read_bytes()
parent = (test.r.WORK/"elm-tests/trial.sfc").read_bytes()
test.replay(root, juniper, parent)
test.gallery(root, test.verify(root, juniper, parent))
```
