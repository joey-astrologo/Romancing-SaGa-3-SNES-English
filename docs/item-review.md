# Reviewed item names and menu checks

[Shop and battle captures](../work/item-fields.html) · [Reviewed exceptions](../tools/item_review.py) · [Replay checks](../tools/item_fields.py)

The Japanese cartridge and the two remaster sources agree on [241 inventory labels](inventory.md). The remaining 14 nonempty records comprise five pieces of equipment and nine placeholder names. The review reads the private database without editing the source matches. The exceptions apply to the expanded inventory.

## Equipment

| Decimal ID | Japanese | Selected English | Local evidence |
|---|---|---|---|
| 64 | 獣人の槍 | Therian Spear | Archive Japanese matches Rev 1. Both English names agree. Unity's Japanese says poleaxe, but the original displays a spear icon and 34 attack. Archive help 65 describes a two-handed spear. |
| 147 | ローレザー | Raw Leather | The English v0.30 lettering reads “Raw leather”. The leather armor icon and the equipment record agree. Unity's “Four Leather” has no support in the Japanese text. |
| 167 | なぞのスーツ | Mystery Suit | Both Japanese references match Rev 1. Unity supplies the complete English name. The comparison patch says “Mystery”. The item has the same equipment mask as Soldier Suit. |
| 172 | ぼろぬの | Worn Cloth | Unity and the comparison patch agree apart from capitalization. The clothing icon and mask match Tunic. |
| 194 | シューズ | Shoes | Japanese and the comparison patch agree. The boots icon and equipment mask match the neighboring footwear. Unity's “Three Juice” would misidentify it. |

The four armor records start at `FE:0180 + 9 × (ID − 96)`. Their category bytes at offset five are `01`, `1D`, `02` and `10`. Mystery Suit has values 32 and 20 at offsets zero and two. The assisted sell list displays it for 5. These checks establish that the game has equipment records for these IDs. They do not establish which items can be acquired in ordinary play.

## Placeholder and empty slots

Rev 1 spells out the hexadecimal IDs for decimal 238 and 246–253 in kana. The expanded inventory labels them **Item EE** and **Item F6** through **Item FD**. The remaster assigns a necklace and three named rings to F6–F9. The corresponding Rev 1 strings still contain placeholder IDs, and their stock icons are bottles. The English comparison patch also uses ID labels for F6–FD. The review keeps EE literal even though the earlier patch supplies a name.

ID FF (255) has two roles. The inventory dispatcher treats it as empty before the new selector can run. In battle, the game reads `FD:0A78` and renders カムシーン, Khamsin. A battle renderer must account for this difference.

Run `python3 -m tools.item_review` to verify all 14 exceptions and reconstruct the reviewed English v0.30 comparison glyphs. The build uses only the verified Japanese source and the database.

## Shop and battle replays

Run `python3 -m tools.item_fields` with Mesen, WLA-DX and the local database. The checker uses temporary cartridges and isolated SRAM. Run `python3 -m unittest tests.test_item_review tests.test_item_fields` for the offline checks.

The [shop driver](../tests/mesen/item_shop.lua) supplies mode 8 and shop ID 2 in WRAM at `0600–0601` when Katarina opens the menu. It seeds the bag with the three longest names and all five reviewed equipment IDs. The buy list reads ten IDs from `FE:97C8 + 10 × shop ID`. The caller at `C5:B182` draws stock, `C5:64FC` draws the eight sell rows and `C5:B02F` draws the sale offer. Each enters the existing `C5:D748` item dispatcher. All six paired captures match pixel for pixel outside the 128-pixel name fields, including prices, icons and balances. The list uses x = 288–415 and the left-hand offer uses x = 64–191. The test stops before accepting a transaction. Ordinary travel, other stock tables and completed purchases or sales remain untested.

The [battle observer](../tests/mesen/item_fields.lua) follows the Japanese Tomahawk route. It checks both length scans at `FE:B5A4` and the name reads reported at `FE:AB02` and `FE:AB1A`. The glyphs match the stock font with a 14-pixel advance. The panels have different widths.

| Battle name | Frame | Interior | Outlined Bold width |
|---|---:|---:|---:|
| Khamsin | 10502 | 82 px | 44 px |
| Longsword | 10580 | 50 px | 57 px |
| Hand Axe | 10680 | 82 px | 51 px |

Longsword would exceed the observed interior by seven pixels. These measurements use Japanese command panels. English battle rendering and any change to panel sizing remain separate work.
