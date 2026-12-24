# Inventory and equipment name fields

The [expanded preview](preview-expanded.md) uses [all 255 English inventory labels](../work/inventory-reviewed.html). The original 241-name configuration below remains a regression reference for the Japanese fallback. See [the shop and battle comparison](../work/item-fields.html) for other display widths.

[All 32 inventory pages](../work/inventory-sweep.html) · [English menus](../work/inventory-english.html) · [Japanese screens](../work/inventory-review.html) · [Replay checker](../tools/inventory_check.py) · [Mesen driver](../tests/mesen/inventory.lua)

**Katarina's equipped items, replacement picker and inventory each draw eight 16-pixel cells per item name.** The 128-pixel fields in the 512 × 448 captures accommodate all 246 measured English name candidates at the approved Bold spacing. Dragon Scale Shield is widest at 103 ink pixels, leaving 25. This supplies the missing screen measurements for the [source-only audit](item-fit.md), whose standalone report intentionally leaves menu capacity unset.

| Screen | Frame | Names checked | Name columns, inclusive | Quantity |
|---|---:|---:|---|---|
| Equipped items | 8160 | 5 | 112–239 | None |
| Weapon replacement picker | 8250 | 6 | 320–447 | 464–495 |
| Inventory | 8820 | 8 | 320–447 | 464–495 |

The replacement list omits two of the test armors. The two right-hand lists leave one 16-pixel cell between the name field and the quantity. Keep this space and the icon to the left unchanged.

## Evidence and limits

Run `python3 -m tools.inventory_check` with the local database and Mesen. The test boots Japanese Rev 1 with the usual isolated power-on and SRAM setup. At frame 7800 it seeds eight bag stacks in temporary WRAM at `7E:F32A`, including one stack of 99. It leaves Katarina's equipment, the ROM and personal saves alone. Controller input opens the equipment, replacement and inventory screens. The command reports a private run directory with the trace, screenshots and result.

At the item call `C5:D768` into the Japanese reader `C5:DE2D`, the source is `FD:0280` plus eight times the item ID. The checker verifies the eight-cell count and every call to `C5:DE62`, including the input byte position, argument and 64-byte destination stride. A two-byte Japanese code consumes one cell. The reader fills remaining cells with `50` after exhausting the source slot. Its final word fetch can look ahead into the next slot. That byte remains part of the next name.

The checker compares all 19 names with pixels reconstructed from the Japanese ROM font. Each source scanline appears twice vertically. The right-hand quantity checks include the inter-column gap and both digit cells. [Tests](../tests/test_inventory.py) guard the source stride, lookahead, double-byte behavior, changed names and missing counts.

## English names and Japanese fallback

Run `python3 -m tools.inventory_english` with WLA-DX, the local database and Mesen. The [builder](../tools/inventory_english.py) creates a temporary Japanese Rev 1 cartridge, saves captures and a trace under `work/`, then discards the ROM. Its `edits(rom)` function returns six physical changes for a pristine Rev 1 image. The caller supplies the checksum when integrating other changes.

Both remaster sources agree on 241 names. The remaining 15 records use the original reader, including ID 255, which denotes an empty slot in the bag. The 512 × 448 mode doubles scanlines vertically, giving the same Bold glyphs a taller appearance than in dialogue.

### Storage

The [selector](../asm/inventory.asm) at `C5:FA00` runs once per item at the call from `C5:D768`. The preceding stock code has already selected an eight-byte record and handled the empty slot. A zero map entry restores the saved registers and flags and jumps to `C5:DE2D`. Other fixed-width strings use their original calls. This avoids a [timing regression in Snes9x](preview-plus.md#how-the-features-fit-together). The Japanese records stay intact. The original routine at `C5:DF0E` copies four 8 × 8 tiles per cell, in top-left, top-right, bottom-left and bottom-right order. Every name includes blank padding to the end of the field.

| Start | Bytes | Contents |
|---|---:|---|
| `C5:D768` | 3 | Call to selector |
| `C5:FA00` | 138 | Selector and tile dispatch |
| `C5:FB00` | 256 | One-based label ID by item |
| `EE:E000` | 7,360 | 230 distinct labels with sixteen 16-bit strip pointers each |
| `C4:D000` | 12,288 | 768 shared 8 × 16 strips |
| `C5:FC00` | 544 | 34 more strips |

Each pointer holds the strip's word offset from `C4:0000`. Doubling it gives the address, with carry selecting bank C5. Sharing labels and strips reduces data from 61,696 to **20,448 bytes**, plus the selector and its call. Tests independently decode each of the 241 names from the edited ROM, check the checksum and verify available padding against known storage reservations. The [combined builder](../tools/plus.py) checks the dialogue allocations before placing these data.

### Replay coverage

The short replay verifies 608 tile reads and destinations for 19 draws, the five equipped names still visible in the picker, and 14 quantity fields. RGB checks include the surrounding screen and icons. The picker excludes Katarina's animated portrait and accepts two cursor phases. Run `python3 -m tools.inventory_english --fallback` to force Greatsword through the Japanese path.

Run `python3 -m tools.inventory_english --sweep` for a paired Japanese and English comparison. The driver closes and reopens the inventory 32 times, replacing the bag with eight more test stacks per page. It covers IDs 0–254 once and repeats Balm to fill the final row. **All 241 English names and all 14 displayable Japanese fallbacks passed.** The original game colors IDs 224–237 and 239 blue. The checker verifies these colors, all ink positions and all 256 quantity fields, then compares every RGB pixel outside the translated name rectangles, including the complete Japanese fallback rows. The [gallery](../work/inventory-sweep.html) shows each pair.

Run `python3 -m unittest tests.test_inventory_english tests.test_inventory tests.test_item_fit` for the offline checks. Shop, storage, battle and dialogue limits remain separate. Source conflicts and Unity-only candidates still need the reviews listed in the name audit.
