# Compact equipped costs on Larch

[Compare the paired Mesen frames](../work/larch-costs/index.html) · [Golden Dragon](../work/larch-costs/index.html#double) · [Dragon’s Descent](../work/larch-costs/index.html#170) · [Relearning Artful Slash](../work/larch-costs/index.html#14650)

This isolated cartridge uses the approved ten-pixel spacing for equipped Skills, equipped Spells and the matching relearn column. Golden Dragon’s 12, Monsoon Slash’s 10 and Dragon’s Descent’s 18 use the same figure masks as Inventory and Equipment. The two 16-pixel cells retain the original alignment of the cost area. The ink masks begin at offsets 8 and 18 inside the pair. A single digit stays in the second position. No abbreviation, font change or new alignment choice is needed.

## Boundaries

C5:46C5 finds 224 of 256 IDs in its category scan. Of those, 221 have numeric cost bytes and the highest numeric value is 18. The other three have the special flag. These are lookup results, not a count of obtainable abilities. C5:48CC passes through the original two-cell formatter and changes its queued tile numbers only for recognized numeric IDs on screens 03 and 04. The separate school starter, level and point displays stay untouched. Invalid injected rows keep the original game’s behavior, including [Everfrost Crystal and Folk Song](skill-linden.md) and [Wind Dart](wind-dart.md). Their stray values do not represent actual costs.

The [assembly](../asm/larch_costs.asm) uses 321 bytes at 5D:FC00 with a 256-byte lookup at 5D:FE00. The builder checks the unused expansion mirror, the 19 Inventory masks and each hook. C5:472F requests a secondary transfer on a fresh list. C5:F4AF handles only the matching list request and passes other secondary transfers to the existing help reader. The trial reuses 704 bytes from 5D:B6C0 and 5D:B900. The one tens glyph and units 0–3 occupy VRAM bytes 7620–775F. Units 4–9 occupy 7E80–7FFF. The split avoids the existing heading and the 7760–7E5F help transfer. It adds no new persistent WRAM state.

## Checks

The [driver](../tests/mesen/larch_costs.lua) uses three paired cold boots of the full Larch cartridge. First, ordinary controls display Khalid’s original list. Assisted rows then show two-digit values, earlier category misses, and single digits replacing tens. Thomas’s list includes the maximum cost 18, his original Squall and forced Wind Dart. The two list routes check 423 full VRAM and party snapshots, 45 rendered costs on twelve screen pairs, native lookup and formatter calls, selected help and opening events. The walking actor can land on a neighboring pose in a screenshot. The Squall comparison excludes that small sprite area.

The third route forgets Artful Slash through the menu. Only after the actual removal does the driver set its learned bit in test RAM. The game displays its cost in the right column and relearns it into slot three. Across 1,481 consecutive frames, the test compares 1,536 bytes of party and related data, sprite memory, cursor and mode, 1,664 bytes of help, and the full 2,048-byte list map with the expected digit substitutions. It follows both runs through the exit fade.

All 16 list uploads end on scanline 257 instead of 252, still inside vertical blank. The corresponding maps change on the original frames. Other recorded unblank scanlines and the final fade agree. These checks cover the measured screens and inputs. Busy secondary queues, unrelated special modes, physical hardware and other emulators remain outside this trial.

## Reproduce

Use the full Larch image at `work/larch/full/test.sfc` with SHA-256 `f35a29351c7f0e08aed11466bec3b92d6ce537f9d6db0e0a091c3d3222855df6`. The [private builder](../tools/larch_costs.py) produces `0b93ddbd4ff3a10271be8b38dad413c8d995eb1d314812e5e54f614b75bc7a67` in memory. No release or shared builder changed.

```sh
python3 -B -m tools.larch_costs --capture --output work/larch-costs/rerun
python3 -B -m tools.larch_costs
python3 -B -m unittest tests.test_larch_costs
```

The first command records a fresh run with two workers. The second checks the archived recordings and rebuilds the gallery.
