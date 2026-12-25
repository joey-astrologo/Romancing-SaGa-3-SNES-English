# Marjoram verification

[Nine-batch progress](../work/marjoram/progress.html) · [Combined gallery](../work/marjoram/second/index.html) · [Story tracker](../work/story-map/marjoram/index.html) · [Measurements](../work/marjoram/second/results.json) · [Console checklist](hardware-marjoram.md)

This private 8 MiB cartridge has SHA-256 `9d2c6468cc2e8ceb2d633aa72675198c80d8b3634332bed4809942ea5cdfa70e`. The 4 MiB Juniper Events ROM and IPS are still the standard preview.

## Loanne

[Event 400](../work/marjoram/second/door/index.html) uses Steam records 62342, 62348, 62358 and 62364. The Japanese conversation has five pauses. Steam has six. The first mention of Monika uses the live name reader and the second is literal in Steam. Each “Lady” leaves five clear pixels before “Monika”. The English rows fit within 128 pixels. An earlier layout rolled the beginning of the last reply offscreen.

The reader checks the exact event end at $53C2E2 and the name call before choosing the graphic. The expanded scene covers 93 marked positions. Four controller replays check all six waits and every white pixel in 31 visible rows each, including repeated lines. The slower pace reaches 401 at tick 9,339 instead of 9,009. A separate replay with only the door change has the same field trace as the full trial. The ten earlier bedroom recordings still pass.

## Continue

After Continue, inactive event 400 now ends at $53C2E2 instead of $FB08B4. At tick 1,450 the flames in four torches differ by 47 logical pixels each. The full Marjoram image equals Fennel at tick 1,449 on Snes9x, bsnes and bsnes2014_accuracy. The [new check](../tools/marjoram_hall.py) requires the exact earlier frame and the expected differences inside each torch. Only the matching cartridge digest uses the revised reference. The rest of the save matrix retains the existing comparisons, including SRAM, events and all 171 screens. Console testing remains open.

## Other checks

The Myules replay adjusts the test controller for the extra English pause. The 95 town and palace recordings cover 413 pictures. In 23,700 consecutive memory samples, restoring only the unused bytes past the active palette list reproduces the Fennel memory digest. This comparison happens offline. The cartridge retains its original movement and randomization code.

[Ellen’s mastery notice](marjoram-knee.md) restores the earlier exit timing on both tested names. The comparison includes 172 files from Thomas and Khalid. [All 42 spells](../work/marjoram/second/spells/index.html) and the 360 encounter trials were rechecked. The story ledger now counts 432 unique Steam entries in 146 scripts. Of 154 scripts visited by the recorded routes, 84 contain some English. Partial scripts count once.

## Local replay

With the earlier private controls available, use `python3 -B -m tools.marjoram` to record into empty capture locations. Individual job names select specific replays. Use `python3 -B -m tools.marjoram_preview --stage` to recheck the existing recordings, build the comparisons and stage the matching private cartridge. A different existing file is preserved. Use `python3 -B -m tools.juniper_journal --preview` for the standard pair.


The targeted regression run passed 146 tests. To repeat it from the repository root, run the following command.

```sh
python3 -B -m unittest tests/test_marjoram.py tests/test_marjoram_chancellor.py tests/test_marjoram_knee.py tests/test_fennel*.py tests/test_dill*.py tests/test_sage*.py tests/test_chestnut_spells.py tests/test_savegame.py tests/test_sycamore_saves.py
```
