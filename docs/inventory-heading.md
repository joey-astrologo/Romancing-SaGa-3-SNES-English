# Inventory heading and Sinon integration

[Menu and shop gallery](../work/elm-banner/index.html) · [Heading choices](../work/elm-banner/choices.html) · [Complete item descriptions](item-help-rows.md) · [Sinon dialogue](tavern-84c.md) · [Elm hardware test](preview-elm.md)

These private experiments start from Elm. They combine the later 84C and 84D dialogue, item descriptions, weapon skill names and a translated heading. Both options retain the approved Bold font. Neither trial changes the standard Juniper files or the Elm hardware image.

## Where the words come from

Steam system record 450 pairs 持ち物 with **Inventory**. The field menu uses this wording. Its 50 ink pixels exceed the original three 16-pixel cells by two pixels. Option A uses a fourth cell and starts at x 288. The word ends at x 337, one pixel right of the banner midpoint. Option B uses the shop label **Items** from the earlier preview. It spans x 297 through 325.

## Shared artwork

Katarina’s field menu prepares 57 cells from FD:F830 before the inventory is selected. The first heading letter also appears in label 9. Redirect that reference to the existing copy at index 33 hex. The position that held the second glyph of label 9 still resolves to the same Japanese character. Label 4 uses the first three cells of label 7 in option A. They are identical. The freed byte extends label 3 to four references. The hook runs on the field menu path and leaves the character creation atlas alone.

The [first wider trial](../work/elm-banner/Inventory/case001.png) used an extra cell on both sides. A numeric overlay overwrote the left one, producing a plus and part of a digit. That build was rejected. Both corrected versions check the entire heading area, including the left edge, against expected ink on 56 screens per route. Four equipment screens verify that changing the atlas leaves the gear display alone.

## What the comparisons cover

- The [menu checks](../tools/inventory_heading.py) compare both heading alternatives with the earlier weapon-skill cartridge and then with the three-row trial. The two runs per choice have 60 matched screen samples each. Each sample includes item state, controller timing and rendered text.
- The separate exit route covers 2,001 frames per version. It restores the original height when closing each extended description. The character creation route covers 440 samples per version across the eight heroes.
- The two forest openings compare 40,180 frame pairs per choice after B49. All 22 grants and 12 screenshots match. Holding ten additional advance pulses in the last shared window aligns the end of the longer script. This changes only the replay inputs.
- The Skills return test compares Elm, Elm with only 84C and 84D updated, and each combined cartridge. The later dialogue leaves the same 93 changed bytes across 25 full WRAM snapshots. The check pins every coordinate and old and new value. Each combined snapshot matches its dialogue-only counterpart exactly. The recorded combat, party, cursor, actor, sprite and subsequent encounter traces match Elm.
- The routing fixture exercises all 3,072 event slots and the existing 244,226 text cursor cases. Another 229,379 probes cover bank 53, the disabled mode, unused bank 55 and neighboring low halves. Exactly 1,068 addresses select English on that new sweep. The selector sees the cursor one byte after the compiler’s glyph position. The old marker bank still contains unreachable data, so marker counts do not measure translation coverage.
- Each combined trial checks nine writes, 27 reloads, 171 save screens, six three-file restarts and six name imports. Julian’s custom ABC name also reaches battle at frame 10,460.
- Three assisted shop visits compare the cold Japanese controller trace to each English layout. Canceling the first quote reserves a zero-count slot in the original game. The later purchase spends 600, the sale adds 4,999 and the unsuccessful purchase leaves the balance at 100. All 16 screenshots match between trials. In the legacy shop harness the jp folder prefix identifies the first input, which is the Inventory trial here. The en prefix identifies Items. The Japanese control is retained separately under work/shops/cold.
- Physical checks, use of the consumables, additional shops and skill availability on later saves remain open.

## Reproduce privately

```sh
python3 -B -m tools.inventory_heading --recheck work/elm-banner
python3 -B -m tools.inventory_heading --capture work/elm-banner-fresh
```

Rechecking rebuilds from the original inputs. Capturing requires a new directory. Both depend on the retained inventory and Elm controls. Use the [tests](../tests/test_inventory_heading.py) to check source guards, layouts, both headers, image identities and the verified menu recordings.
