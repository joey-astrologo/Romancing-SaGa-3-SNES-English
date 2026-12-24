# Item and equipment name widths

Run `python3 -m tools.item_fit` after the private database build. The [audit](../tools/item_fit.py) checks every row against the Japanese Rev 1 ROM and writes [the local measurements](../work/item-fit.json). It opens the database read-only and leaves the source files and playable build unchanged.

The [fixed item table](formats.md#sfc) has 256 eight-byte slots at file offset `3D0280`. The audit measures the expanded Bold lettering at its existing spacing. The menu estimate uses the ink width without an outline, following the [business font study](business.md#english-spacing). The report also gives the width with a one-pixel outline on both sides.

| Source evidence | Slots | Treatment |
|---|---:|---|
| Consistent Japanese match and matching English in archive and Unity | 241 | Measure as candidates |
| English only in Unity | 5 | Measure separately and review slots 147, 167, 172, 194 and 255 |
| Source conflict or differing Japanese | 5 | Hold slot 64 and slots 246–249 |
| Japanese placeholders in the English field | 5 | Hold slot 238 and slots 250–253 |

All slot numbers are decimal. At slot 64 both English fields say “Therian Spear” but their Japanese references disagree. Check the Unity-only names in context, particularly “Three Juice” for シューズ at slot 194.

The [reviewed labels](preview-expanded.md#item-names) resolve 14 nonempty rows separately from the raw source audit. Keep the original audit counts as a record of which fields had independent agreement.

## Storage and screen space

The 246 measured slots contain 234 distinct names. With one byte per English character and no terminator, 210 names would exceed eight bytes. Their visible widths are a separate question. The three widest are Dragon Scale Shield at 103 pixels, Dragon Scale Blade at 101 and Dragon Scale Coat at 97. The [later screen measurements](inventory.md) confirm 128 pixels in each of the three tested item fields. Other screens using item names still need their own measurements.

## Battle command evidence

Add `--battle PATH/TO/hand_axe.png` to check an existing Japanese [Tomahawk capture](skill-help.md). The audit compares the command panel against the saved mask for frame 10680. Ellen's weapon is `1E` in hex, or slot 30. Between the dark inner frame edges at x = 29 and 112, the command panel spans 82 pixels. Hand Axe measures 49 pixels of Bold ink and 51 with an outline. This geometric upper bound applies only to the observed panel. The usable text region, renderer and English positioning still need an in-game check.

Run `python3 -m unittest discover -s tests -p 'test_item_fit.py' -v` for the [regression tests](../tests/test_item_fit.py).
