# Petunia · Ellen’s opening line and Yarmouth battle labels

[Before and after](../work/petunia/index.html) · [Three visits to Ellen](../work/petunia/c403c1ce/sinon/index.html) · [Yarmouth](../work/petunia/c403c1ce/battle/index.html) · [Checks](../work/petunia/verified.json)

Petunia adds Steam records 49652 and 49664 in 47B to [Aster](aster.md). The running total is 942 distinct active Steam records in 342 field scripts. These counts exclude the seven battle labels. The 8 MiB build is private and still partially translated.

## Loanne

The original 3B 0A place token remains in the script. The 15 new text positions and final separator occupy 4F:86C0–8713. A read from bank 4F must match the event, depth, return cursor, limit, place buffer, length and three source bytes before it can select one of three Bold blocks. These blocks include the end of the preceding word and the period after Sinon. The fallback keeps the existing bank tests. Mesen ran 824 request pairs, with three matches and 765 legacy requests checked for timing. A separate probe exercises 276 name branches and the combined marker table.

The full 214,724-frame approach from boot has identical records and 15 identical pictures. Three pairs continue from frame 214,674. The solo route uses 577 frames, Thomas uses 2,955 and Khalid uses 2,535. Each route reads the same town buffer seven frames later in the English text. Each keeps its original input sequence, party state, event durations, game clock, funds, random cursor and return to play. The English rendering is checked pixel by pixel, including the lower window when both speakers appear.

## Yarmouth

The [revised reader](bluebell-battle.md) restores the unrelated palace and forest paths. The paired recordings change 68 and 132 frames. Seven of 78 CPU samples capture differences during transfers. Of 73 focused requests, seven use the new labels. Deliberately mismatched variants can still return one scanline later. All 31 unrelated or previously supported calls retain their timing. The lower window still partly covers the other Warbat as in the original.

## Compatibility

The two layer orders yield identical bytes. The revision passes the earlier bedroom, outpost, kitchen, palace, custom name and workshop checks, 604,677 routing samples and 12,288 edge samples. Snes9x, bsnes and bsnes 2014 Accuracy cover nine save writes, 27 reloads and 171 screens. Hardware testing is deferred.

```sh
python3 -B -m tools.petunia_stage
python3 -B -m tools.petunia_report
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_petunia tests.test_aster tests.test_bluebell_battle tests.test_primula tests.test_cumin_progress
```
