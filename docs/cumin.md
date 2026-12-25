# Cumin · Four changes in one emulator trial

[Overall progress](../work/cumin/progress.html) · [Paired pictures](../work/cumin/paired/index.html) · [Measurements](../work/cumin/paired/results.json) · [Story tracker](../work/story-map/cumin/index.html)

The 8 MiB private test image has SHA-256 `6ae016fbb4c55810f57299e5c4d7037191eef042c1519052883eafb73602610e`. Four controls each omit one change. Rebuilding the four edits in reverse order must produce the identical image. Cumin inherits the provisional layouts from [Sorrel AB](sorrel.md). [Chervil](chervil.md) remains the playable trial. [Juniper Events](preview-juniper-events.md) remains the standard 4 MiB cartridge and IPS.

## Matched recordings

| Change | Evidence from the combined image | Limit |
|---|---|---|
| [Julian in Loanne](../work/cumin/julian/index.html) | 12 paired conversations, 152 pictures and 66 English window checks. The walk starts from the same palace checkpoint as the opening campaign. | Sarah, Ellen and Thomas have separate follow-up replies still in Japanese. |
| [Door at Thomas’s house](pidona-home.md) | 19 paired visits, 54 text advances and four quest follow-ups. The separate Thomas route matches its control across 137,415 samples and 68 pictures. | Only the ordinary visit counts in the tracker. The absence reply uses a temporary flag. |
| [Army victories](oregano-menu-awards.md) | Eleven award IDs, the short Victory notice, 26 changed pictures and two complete controller schedules. | Three rewards occurred during play. Eight needed assisted selection. |
| [Three enemy names](../work/cumin/targets/index.html) | 144 selections. The target name is the only changed region in 3,525 of 17,025 sampled pictures. The other pictures match. | Evil Ogre still needs more room. |

The first memory difference between the independent and combined Khalid target recordings occurs at frame 35,890. Both versions of the target experiment now include the army change. For each version the 19,700 samples through the first field frame match the corresponding separate army replay. The later target snapshots differ from the earlier trial within the strategy display data at $03DB–0457. The target test still compares full memory, battle choices, controller inputs, random cursor and captured video against its own control.

## Battle item replay

The first recordings watched FE:AADA. The new reader uses ED:6070 for 17 of the calls. The three Mesen item drivers now log the physical address and clock in `target-entry.log` and use the equivalent original address in `draw.tsv` for register comparisons. All 17 enter eight master clocks earlier. One later Dust draw at frame 10,084 begins two master clocks earlier. The verifier checks this specific difference, the 17 entry clocks and every other recorded draw clock against Sorrel. The existing battle checks compare 988 data files and 31 fixed frames across eight routes. The skill, spell and wide menus, camp keyboard, wallet and guest room checks also passed.

## Extended regression run

The [combined results](../work/cumin/paired/extended.json) include 12 boot configurations, nine writes, 27 reloads, six player imports and a separate battery check with 24 imports and three restarts. Of 360 paired forest exits, 286 reached an encounter on the same frame and 74 reached the time limit on both sides. Both script probes confirmed 3,072 slots and 6,064 marked starts in bank 53. The native 532 entry remains in FB.

The spell comparison covers 42 distinct spells and 125,830 brightness writes. Against Sorrel, only Sunshine changes brightness timing. All 36 differences are within vertical blank on the original scanline, by at most 24 master clocks. Sorrel and Cumin without the three new targets agree. Adding only the targets to Sorrel reproduces Cumin’s timing and captured layers. The same independent target control accounts for twelve earlier C2:44DB samples in AA, B1, C0 and C1. Eleven move eight master clocks and one moves twelve.

In two Squall replays, 31 of 65 buffered screenshots differed between runs. All 43 logs and data files matched. Two frames needed additional archived references. Frame 10369 matched Dogwood Joined and 13327 matched Coriander. The verifier checks their ROM identities and the complete set of logs. It admits these pictures only at the corresponding frames.

## Coverage

The combined trial adds Steam records 50639, 50459 and 50472 in Loanne and 65659, 65686 and 65700 in Pidona. The tracker counts 484 records across 165 scripts. Of 158 scripts visited in controller recordings, 96 contain at least one English record. Thomas can pass the door without reading a line.

Compared with Sorrel, the Loanne walk adds 488, 48C and 491. Event 488 chooses the next speaker through branch destinations. It has no explicit call instruction. Pidona no longer needs the B74 Japanese plural suffix. Event 532 keeps its original entry and continues in bank 53. The script tracker includes both ranges.

Of the [other 62 scripts](../work/story-map/cumin/audit.json), two contain direct lettering. BE0 handles grammar in the pub. The [optional army report](army-sitrep.md) remains out of the trial because the earlier experiment moved soldiers under a second input schedule. The remaining 60 include 19 with calls and 41 without. Unvisited branches, menus and graphics still require separate checks.

## Recheck locally

With the private recordings in place, run these commands from the project root.

```sh
python3 -B -m tools.cumin_checks
python3 -B -m tools.cumin_extended
python3 -B -m tools.cumin_progress
python3 -B -m unittest tests.test_cumin tests.test_cumin_progress tests.test_cumin_items tests.test_cumin_extended tests.test_story_map
```

For fresh recordings in a separate workspace, first run `python3 -B -m tools.cumin`, then the paired checks, then `python3 -B -m tools.cumin_routes`. Run `record_brightness()` and then `record_clocks()` from `tools.cumin_extended` before the extended verifier. Use `python3 -B -m tools.cumin_items --record` for the separate item replay. Keep the original controls and earlier project recordings. Never mix trials in one recording directory.
