# Rosehip · Pidona, Loanne and Yarmouth

[Gallery](../work/rosehip/index.html) · [Verified data](../work/rosehip/verified.json) · [Order script list](pidona-order.md) · [Dialogue storage](quince.md) · [Battle tests](oleander.md)

The 8 MiB private image builds on Primrose. The field count reaches 778 distinct Steam records in 265 scripts. One record in event 510, Steam 64550, was already in the count. Rosehip adds 25 records in Pidona and 11 in Loanne. Of the 18 changed selectors, 17 add English to a previously untranslated script.

## Playing the changes

* [Pidona](../work/pidona-order/rose/index.html) covers Cain’s follow-up, Nora’s options, the closed door, the clerics and the confrontation with the Divine Order. Two routes start from power-on. Some branches require temporary party or story flags, including the Black and Herman versions. The 28 joined checks compare 131,206 frames, 247 images and 155 text samples. The old 510 text stays in place in bank 42. Its selector now points to the expanded version in bank 4D.
* [Loanne](../work/hibiscus/advisors/paired/index.html) covers leaving the throne, reaching both Domestic limits and deciding whether to spend 10,000 aurums on each of three requests. The assisted checks include declining with B. A short tap cancels on the first selectable frame. The longer labels finish drawing three or four frames later. The recordings verify the immediate result. A natural Mikhail playthrough is still pending.
* [Yarmouth](../work/rosehip/559cf439/battle/index.html) covers five command names when the menu opens and when B cancels Defend. Both recordings reach the original defeat. The comparison isolates the command code by adding it last. Memory differs on 1,448 of the 54,350 cold frames, during the battle. The party, movement, decisions and random cursor match. The command comparison checks the visible pixels across 8,005 battle frames. The actor headers and Warbat names remain Japanese here.

The [timing trial](../work/pidona-workshop/exit/index.html) for the single automatic reply after declining to help Nora remains separate. The original delay leaves 69 frames for the finished English line. The proposed delay gives 229 frames. The decision concerns reading time, so it stays separate from delegated spacing choices.

## Reproduce the checks

Use the local game inputs and retained private emulator evidence. The first command verifies the patches in both orders, the new bank, the comparative routes and the save tests before exporting either file.

```sh
python3 -B -m tools.rosehip_stage --stage
python3 -B -m tools.rosehip_report
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_rosehip tests.test_quince tests.test_cumin_progress
```

The selector and character tests include 3,072 slots and 539,141 cursors. The latter include a full 65,536-position scan of 4D. The tests also check bank numbers, bounds and the old 5F4 timing. The cartridge passed 12 boot cases, nine save writes, 27 reloads, 171 save screen checks and six earlier save imports. FXPak Pro testing is deferred to a later milestone.
