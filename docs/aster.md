# Aster · Sarah and Ellen

[Local comparison](../work/aster/index.html) · [Both choices and spelling checks](../work/aster/c4c7c3e1/sisters/index.html) · [Scene details](crocus-sisters.md) · [Storage](primula.md)

Sarah uses the keyboard name Luna on the route from power-on. Thomas and Khalid each give a different travel reply, followed by a choice. Depending on the answer, the party leaves with two or three characters. Eight controller continuations cover two companions, two answers and two reading speeds. Six additional continuations supply other spellings. The player-facing change adds eight Steam records in two scripts, bringing the totals to 940 and 341. The earlier line about returning to Sinon still uses Japanese. This is a partial private build.

## Verification

The original bedroom gate now chains from 6B:0A87 to a check at 6B:0B00. This new check admits a single speaker command by bank, cursor and limit. The last event number may be either 490 or 492. A stock name follows the static Bold branch and names entered using the keyboard use the existing compositor. An identical spelling must give an identical picture. The question mark is one blank column after the final letter, including after eight W’s. The previous 4D reader and its timing are preserved.

The two events occupy 4F:83C8 through 4F:86BE with the final separator at 86BF. There are 144 new marker positions and 12 explicit waits. The isolated [Help comparison](../work/primula/final/index.html) preceded installation of this reader. The live-name check adds 276 branch probes. The earlier 4,713 paths, both 74,184-sample marker sweeps, 3,072 selectors, all 604,677 combined routing samples and the 12,288 separate edge samples are verified. Earlier checks include the bedroom, outpost, palace, workshop, kitchen and save compatibility. Physical testing remains deferred.

```sh
python3 -B -m tools.aster_stage
python3 -B -m tools.aster_report
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_aster tests.test_crocus_sisters tests.test_primula tests.test_cumin_progress
```
