# Hawthorn · private 8 MiB trial

[Comparison gallery](../work/hawthorn/actor/index.html) · [Test ROM](../work/hawthorn-hardware/RS3-Hawthorn-ExHiROM.sfc) · [Recorded checks](../work/hawthorn/actor/results.json) · [Script tracker](../work/story-map/hawthorn/index.html) · [Regression tests](../tests/test_hawthorn.py)

The tested cartridge has SHA-256 `4a032320cf440bfb4d5dc188ae6453dd23a159f7ebefc5bd3da99b92d8faffab`. Keep a separate save. The standard [Juniper ROM and IPS](preview-juniper.md) remain at 4 MiB. Physical testing of this 8 MiB revision is pending.

## What to try

* Follow Khalid past Katarina and into the throne room. [Event 861](laurel-palace.md) uses three Steam records over nine reading stops. The first speech takes one extra press. The controller replay returns through victory at frame 71,860. Mikhail’s [subsequent thanks](throne-return.md) is a separate experiment.
* Compare Thomas’s [spell commands](holly-short.md) and [longer announcements](larch-strips.md). The two approved placements have 40 pixels on either side and three before the exclamation mark. All 36 spells here are tested in Thomas’s first position. The last [six wider spells](laurel-wide.md) have their own trial. Spell selection, MP and enemy HP are assisted in the coverage recordings.
* Change characters in Skills and Spells. Check the 10-pixel [attributes, levels and costs](larch-levels.md). There are 1,012 video snapshots across three trials. The [two-digit minute display](laurel-clock.md) is approved separately.

## What the tests caught

The first combined cartridge changed a memory sample at frame 52,863 and later missed the throne victory. Reverting the new window-width branch restored the earlier approach. Bypassing the detour for widths above eight recovered the battle but added eight brief differences at four refreshes. The final handler checks Thomas’s row before invoking the wider spell code. The same battle now agrees on every displayed frame, party block and bank 7F sample. The original [85 temporary differences in bank 7E](laurel-palace.md) remain pinned, including the three unexplained intermediate values. The two earlier attempts remain negative tests.

Water of Life uses the same stage, label and timing as the centered spell trial. Relative to Laurel two reads occur 772 and 760 master clocks later on the same scanlines. The observed command animation differs from Laurel and matches the centered trial. Two initial Mesen item logs contained a repeated final callback. Fresh independent runs for Depetrifier and Supreme verified all expected records. The initial files are preserved.

Across eight item runs, the first fights, inventory, return to the field and party agree through 54,517 recorded frames with the later roaming differences described below. The first difference on seven routes is enemy movement after leaving Inventory. An isolated comparison traced that change to the selector edits. The character, command, random cursor and position checks remain active up to the next encounter.

In [128 paired exits](../work/hawthorn/actor/results.json), 51 subsequent contacts came earlier and 62 later. Seven occurred together and eight pairs had no contact within the observation window. The [additional study](../work/hawthorn/split-exits/results.json) varied both exit presses on the two items with the largest contact count differences. The counts were 73 and 72 in 120 pairs for item 3 and 75 and 70 for item 7. Each set shares checkpoints, so the results cannot establish a game-wide encounter rate. Further work is testing a selector that preserves the earlier timing.

Three emulator cores passed 12 boots, nine writes and 27 reloads. All 3,072 directory entries and 473,605 cursor probes passed, including the 163 additional English markers in event 861. Much of the script and business game remains in Japanese.

## Reading the story tracker

[Laurel](../work/story-map/laurel/index.html) has 241 unique Steam text records across 66 scripts and Hawthorn has 244 across 67. The [tracker](../tools/story_map.py) merges source references from each compiler. Shared passages count once, alternate surnames count individually and six pause-only records are excluded. The names of the scripts that actually ran come from sampled program counters inside the captured directory intervals. A call can finish between samples. The tracker covers eight partial openings, including additional power-on captures for Julian, Katarina and Mikhail. It shows 29 scripts with English among 66 observed scripts on Hawthorn. A script with one translated line may still have many untranslated branches.

## Recheck

The first command verifies the recordings before staging a local test cartridge. The original recordings and negative controls are required for the regression suite. Use an unused directory under work/hawthorn with the capture option for another campaign recording. The item delay studies are stored separately.

```sh
python3 -B -m tools.hawthorn --recheck work/hawthorn/actor --stage
python3 -B -m tools.hawthorn --capture work/hawthorn/repeat
python3 -B -m unittest discover -s tests -p 'test_hawthorn.py'
python3 -B -m unittest discover -s tests -p 'test_story_map.py'
```
