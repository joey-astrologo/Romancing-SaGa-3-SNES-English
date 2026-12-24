# Skills and Spells selectors

[Compare the corrected cartridges](../work/larch-levels/joined/index.html) · [Ordinary Thomas](../work/larch-levels/joined/index.html#f13830) · [Squall’s cost](../work/larch-levels/joined/index.html#f14460) · [Two school rows with equipped spells](../work/larch-levels/joined/index.html#f14820) · [Display limits](../work/larch-levels/joined/index.html#f13560)

Both actor selectors now use the ten-pixel columns already used in Equipment. The point figures for HP, LP, WP and MP already had that spacing. Their artwork, slash placement and warning colors stay unchanged. The new fields are physical and magic defense, seven attributes, five weapon levels and up to two magic levels. A school starter’s blue **1** moves one pixel left to align with the units column in the [equipped cost list](larch-costs.md). The school still grants the starter. A forced unrecognized ID still goes through the game’s ordinary missing-category behavior.

## Selector and school handling

C5:3C04 and C5:3C74 already enter [Equipment’s selector](yew-equipment.md). The [new helper](../asm/larch_levels.asm) extends the command test at 5D:FB46 to accept 00–02 for Equipment, Skills and Spells. The existing party size and title checks, unsupported-title fallback, and oversized level guard remain in place. Level bytes come from actor offsets 25–29 and the first two nonzero offsets 2A–2F in hex. The actor’s maximum HP appears on the right. The left column shows current HP. The diagnostic example with 75 and 999 deliberately changes only the maximum.

C5:5334 prepares school rows one transfer before the equipped list. At C5:537B the trial requests the existing numeral masks together with the school names. C5:53B4 selects tile 036A for the blue 1, retaining the palette. Without the earlier upload, this reference could be visible one frame before its glyph reached video memory. The equipped draw keeps its own refresh. The new helper occupies 27 verified mirror bytes at 5D:FF00–FF1A. No additional font or permanent WRAM area is required.

## Khalid and the secondary transfer

The original Costs overlay on the combined cartridge `8b5e0f3c` failed Khalid’s fixed-input route. The first sampled difference was the party-area digest at tick 7565. Retaining the global C5:F4AF hook while removing the two list hooks reproduced the difference. The original all-purpose call had been doing extra work even for transfers outside the list. Keep the earlier trial for historical menu comparisons only.

The [queue correction](../tools/larch_levels.py) restores C5:F4AF and the exact previous instruction path for every destination except 3BB0. It starts at 45:630A, after the destination guard. In modes 03 and 04 a 704-byte request now selects the split numeral upload. The actual destinations for the numerals are unchanged. The displaced size comparison at 5D:FCB0 returns to 45:6310 so the usual 832-byte help page and native fallback retain their handlers. The corrected trial uses the already reserved space. The marker shares the destination used by help, so a future 704-byte native transfer to that same address in either mode would need a new discriminator.

| Private variant | SHA-256 prefix |
| --- | --- |
| Larch Costs before the queue correction | `0b93ddbd` |
| Larch Costs plus selector and school changes before the correction | `b77b7de9` |
| Laurel control with the approved Monika lettering | `5dc62de7` |
| Laurel with corrected equipped costs | `0c7eaca9` |
| Laurel with corrected costs, selectors and school starters | `036e4f6d` |

Both corrected combinations matched the Laurel control on the power-on Khalid replay through frame 51,630 in Snes9x. Each comparison included all 49,130 logged states, 19,700 full memory hashes and 20 screenshots. The second schedule waits longer on four dialogue pages. All 21,400 recorded states and six screenshots matched on that replay too. The slower test ends before the army battle.

## Mesen coverage

Each pair starts from fresh boots with matching SRAM. The Skills route navigates all six actors, wraps to Julian, selects Khalid, views his list and help, and returns to the field. The Spells route checks the six actors and Thomas’s ordinary Squall first. It then temporarily sets two schools per page in emulator RAM to cover all six starters, restores the original school and exits. The extra display test supplies weapon levels 0, 9, 10, 50 and 99, two magic levels, warning colors and maximum-width counters. It combines school spells with Snooze and Dragon’s Descent at costs 3 and 18. These are display tests and do not establish normal progression limits.

The [driver](../tests/mesen/larch_levels.lua) and verifier compare 7,623 state samples, 1,012 full video, sprite and party snapshots, 42 settled panels and 22 list screenshots per pair. Screen comparisons omit the animated portraits. Sprite memory is checked independently. The school map and mask must arrive together at input +6, before manual costs. The direct selector finishes the English panel at +7 instead of +9 and removes 14 instances of forced blank continuing through scanline 11. The controls, draw returns and actor changes remain on the original frames. The separate full memory comparison checks that the queue correction preserves the standalone display for every sampled frame on both sides, including the automatic help turns. These checks cover the tested controls and emulators. Physical hardware and other consumers of the secondary queue remain untested.

## Recheck

The [standalone gallery](../work/larch-levels/index.html) and corrected comparisons use the local Larch full image, the historical combined Costs cartridge at `work/laurel/paired/test.sfc` and the control captures under `work/laurel/clean`. The following commands verify the saved runs, then optionally produce a fresh set under a new directory.

```sh
python3 -B -m unittest tests.test_larch_levels
python3 -B -m tools.larch_levels --joined
python3 -B -m tools.larch_levels --joined --capture --output work/larch-levels/rerun
```

For integration, `reader(image)` applies only the guarded queue correction on top of a cartridge with the original Costs changes. `edits(original())` supplies just the four selector and school changes. They can be overlaid in either order with a checked join. Neither helper exports a build.
