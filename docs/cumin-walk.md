# Three visits to Julian from power-on

[Compare the three routes](../work/cumin-walk/index.html) · [Thomas in detail](../work/cumin-walk/thomas/paired/index.html) · [Measurements](../work/cumin-walk/results.json)

These six Snes9x replays compare [Cumin](cumin.md) with the [travel trial](cumin-travel.md). The controller chooses a protagonist and enters Luna. The recordings start with fresh saves and use no state loads, memory edits or forced encounters. Checkpoints used to find a route are separate from the final recordings.

| Protagonist | New dialogue events | Frames per run | Return to play | English windows checked | Different background pixels at the end |
| --- | --- | ---: | ---: | ---: | ---: |
| Thomas | 489 | 116,821 | 116,790 | 11 | 46 |
| Sarah | 48A, 48B | 198,283 | 198,119 | 7 | 4 |
| Ellen | 48D, 48E | 226,039 | 225,804 | 9 | 0 |

The differences are confined to the fire and shelf above the party. Each pair agrees on the map, position, party, random cursor, quest outcome and frame of return. The translated pages match the Bold font masks. Sarah’s English “I get it.” uses one extra confirm press, held for frames 197743–197745. The report marks the Japanese page shared by the two comparisons. Thomas and Ellen use the same inputs in each pair.

Thomas follows the existing route for 114,800 frames before turning toward the pub. Sarah and Ellen follow their original camp recordings through frame 37,000. Four button releases for the rumor pages were applied after the original recorder stored the controller state. The new tapes reconstruct those releases and compare every earlier field and party sample, 35,870 for Sarah and 35,510 for Ellen. Beyond camp the two routes encounter different enemies on the way to Castle Leonid and back. Both arrive outside the pub. Their natural quest flags lead to the ordinary replies. The alternate travel replies in 490 and 492 still have assisted coverage only.

[Sarah’s command panel](../work/cumin-walk/sarah/paired/trial/t105841.png) shows 長弓 and イド・ブレイク. The [Id Break action title](thyme-actions.md) uses a separate renderer. [Ellen’s panel](../work/cumin-walk/ellen/paired/trial/t122239.png) already shows Hand Axe and Tomahawk. Both images are pinned for follow-up comparisons.

## Verification

Run `python3 -B -m tools.cumin_walk_thomas` and then `python3 -B -m tools.cumin_walk_check` to validate the recordings and rebuild the galleries. Run `python3 -B -m unittest tests.test_cumin_walk` for the regression cases. With the earlier Cumin and travel evidence present and empty output folders, record using `python3 -B -c "from tools import cumin_walk_thomas as t, cumin_walk_sisters as s; t.record(); s.record()"` before verification.

The recordings exercise existing experimental text. They add no Steam records or new playable image. The combined Cumin ledger keeps its original eight recordings for comparison.
