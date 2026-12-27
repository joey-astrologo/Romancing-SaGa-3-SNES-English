# Phase 4 · Combined Starflower review

[Comparison](../work/phase4/index.html) · [Measurements](../work/phase4/verified.json) · [67 retained checks](../work/phase4/tests.log) · [Four combined checks](../work/phase4/combined.log) · [Progress](../work/cumin/progress.html#pace)

The twelve updates from Polyanthus through Starflower reproduce the staged 8 MiB image. The IPS applied to Japanese v1.1 produces the same bytes. Of 96,909 distinct assigned bytes, only the business updates revisit an earlier Phase 4 assignment. Each layer verifies its parent. The army directory still accounts for 153 messages with words. The current field reader can use 14,880 bytes in 4D, 42,896 in 4F, 21,224 in 75 and 35,136 in 73 before alignment and individual placement limits. These figures only describe the surveyed field pools.

## Coverage and limits

- [Business](mimosa.md) covers 536 message slots, 255 properties and 26 towns. The setup and defense replays on Mimosa and Starflower have identical event logs and 44 matching state samples. Eleven out of 44 ordinary screenshots differ during animation or redraw. At tick 3000 the quarter balance can show the prior display. Both state records say 439,942 and both screenshots agree at 3060. The [synchronous observer](../tests/mesen/trade_redraw.lua) captured sprite, palette and video memory on both cartridges at all 44 points and six surrounding ticks. All 50 comparisons agree byte for byte. Keep the 19 provisional labels, natural triggers and a complete campaign for Phase 7.
- [Opening](oxalis.md) and [staff roll](snowdrop.md) cover the four prologue cards and all 18 staff cards. The [unassisted title loop](../tests/mesen/attract.lua) reached all five map displays, F0–F3, army 10, map 37, the title and a second eclipse. The four overlays have 28,101 foreground pixels. The second eclipse matches through the last referenced tile at capture offset 2BA0 exclusive. Unused bytes from 2C00 onward differ. The demonstration pictures were sampled. There was no extra caption in the samples.
- [Tournament](hollyhock.md) covers 16 teams and the special formation. The combined draw agrees on the roster, 16 tile uploads, selection and first fight. The [map](edelweiss.md) retained all 64 placements and 1,255 matching ordinary travel ticks, including the Myules arrival.
- [Army drills and tank entrances](meadowsweet.md), [spell lessons](starflower.md), [government](jonquil.md), [Fullbright](foxglove.md) and [combat graphics](combat-art.md) have separate evidence. The drills and spell lessons use assisted event entry. Natural sequences and rare effects remain for final validation.

## Story boundary

Fullbright’s instructions, government help and the tournament rules are on the cartridge. The Minstrel’s relic list in 8CB is spoken during a performance. The Matriarch trials, Professor scenes, conversations at business entrances, registration in 5CC and dream items in 572 belong to quests. Keep the last two trials out until their layout and timing are resolved. The 17 remaster region names have no identified SFC map cursor call. Reopen the appropriate inventory for any new display found during story work.

Run `python3 -B -m tools.phase4` to verify existing evidence and refresh the gallery. Use `python3 -B -m unittest tests.test_phase4` for the combined checks. The optional `tools.phase4.capture()` fills missing recording directories. It leaves existing captures intact.
