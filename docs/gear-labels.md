# Equipment headings and Remove

[Compare the Mesen screenshots](../work/gear-labels.html) · [Builder and verifier](../tools/gear_labels.py) · [Controller replay](../tests/mesen/gear_labels.lua)

Katarina’s equipment menu now shows **Arms**, **Armor** and the blue **Remove** command. Both headings have two 16-pixel cells before their existing colons. Weapon requires 38 ink columns, Arms uses 26 and Armor uses 31. Remove uses 39 of its 48 available pixels. All three keep the dialogue Bold shapes at high-resolution menu scale.

The stock hand can briefly obscure the bottom three logical pixels of the final r in Armor when choosing a replacement. The test checks the entire glyph in the staging buffer and allows exactly that overlap on the screen when the glove is present. The full word is visible between blinks. No cursor or panel was moved.

## Where the text comes from

The equipment headings use the second menu glyph list at `FD:F8FF`. In the index list `FD:F943–F975`, tile IDs 31–34 occur once each, in records 0B and 0C. Mesen sees these records pass through `C5:DC62` for the two three-cell rows. Four of the 38 glyphs use English pointers. The colons and every other glyph continue through the original reader. The party menu uses this shared load. C5:3411 checks the menu mode and jumps to C5:29E0 only in mode zero. Character creation keeps the original reader at C5:341E. An earlier trial also ran the English equipment reader on character creation and reached the tavern one frame late on Snes9x. The check covers the measured records and route, and cannot exclude another caller drawing the same tiles directly.

The equipment stats call at `C5:5939` loads 24 glyphs starting at `FD:FA23`. Remove occupies cells 2–4. A private pointer list for this call keeps the other 21 entries and leaves the shop and inventory tables alone. The two eight-byte entry points use `C5:2AAA–2AB9` and reuse the reader at `C5:F96C`. Tables and graphics occupy `D6:BDC0–BF1B`.

## Replay

Run `python3 -B -m unittest tests.test_gear_labels` for offline checks. Run `python3 -B -m tools.gear_labels` with the local sources, WLA-DX and Mesen for a paired Roster replay and gallery. A combined build can call `replay(root, base, image)`, `verify(root, base, image)` and `gallery(root)`. The combined control retains the Skills graphics and restores the two original readers for equipment.

Both runs use a fresh boot, blank SRAM and controller input. The replay opens the menu in Katarina's room, checks both heading rows, opens the Silk Shirt picker, selects Remove and confirms. The checker compares both full staging buffers, menu timing and eight screens. It ignores the animated portrait and cursor regions outside the labels. Each screen includes a 128-byte character sample and 128 bytes beginning at `7E:F300`. The equipped item at `7E:F04B` changes from A9 to FF and its bag entry at `7E:F32E` changes from FF 00 to A9 01. Both samples must match the control every time. The combined Field replay includes the mode check.

The standalone image built on Roster has SHA-256 `deef361e1dcb24fa272bffa1d62e876c5cbf614daa2dad23fff5520094d07272`. The profile that appears before opening equipment, other item descriptions and unequip restrictions on different gear need separate coverage.
