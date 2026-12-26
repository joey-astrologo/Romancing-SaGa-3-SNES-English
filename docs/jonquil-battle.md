# Yarmouth after the first Warbat

[Six paired views](../work/jonquil-battle/aligned/index.html) · [Counts and timing](../work/jonquil-battle/aligned/results.json)

The ordinary rapid-confirm route misses two formations. Changing Thomas’s party commands during the same square encounter reveals Soilfish and a pair of Warbats. The trial adds four upper titles and three lower name positions. It uses the same three earlier [Robin speech](sundew-robin.md) recordings as controls. No text, position or punctuation on those bubbles changes.

The independent source is Jonquil `9853717c9d95d653ca85a65142bf2e5c5d9223257cdebb2430dd2fdebde5e23c`. The isolated result is `a675c8607e1af8206f72fa1d130f44e4eadbc10a5538fb9f628f942ec1be2ff6`. No public build is written by this study.

## What appears

The local slots database matched every original record and Japanese name to Steam. The upper titles and names carry no exclamation mark. The trial uses the approved Bold face. Margins count blank columns from the inside of each panel to the ink.

| Japanese | Steam | Source | Actor | Origin | Margins | Changed frames |
|---|---|---|---|---|---|---|
| 空気投げ | Tumble | Skills 154 · FD:2DC4 | 153D | 0105 | 11 / 11 | 52,231–52,264 |
| 毒撃 | Poison Strike | Enemy skills 32 · FD:3300 | 1597 | 0105 | 2 / 2 | 52,387–52,420 |
| 土魚 | Soilfish | Enemies 18 · FD:0B10 | 1597 | 1107 | 3 / 3 | 52,389–52,420 |
| ワーバット | Warbat | Enemies 17 · FD:0B08 | 1597 | 120B | 25 / 25 | 53,077–53,108 and 54,255–54,286 |
| 毒牙 | Poison Fangs | Enemy skills 31 · FD:32F6 | 15A6 | 0105 | 2 / 3 | 53,400–53,433 |
| ワーバット | Warbat | Enemies 17 · FD:0B08 | 15A6 | 1909 | 25 / 25 | 53,403–53,433 |
| キック | Kick | Skills 150 · FD:2D9C | 153D | 0105 | 10 / 10 | 54,065–54,098 |

The first three entries occur on the Matador tape. The rest occur on the Piercing Lightning tape. Warbat at 120B is the same actor that already had a translated 1105 name in a different formation. Its lower panel still overlaps part of the other enemy, as it does in Japanese. Both new lower Warbat placements preserve their original footprints.

Poison Fangs reuses the [existing Warbat shape](redbud-wave.md). Poison Strike fits that same frame. Both upper strips extend 40 pixels right, over static sky and masonry. Each of the 68 extended pictures is checked against the same area 40 frames before the draw. The spare pixel in Poison Fangs goes on the right. Tumble, Kick and the lower labels retain the native panel sizes.

## Dispatch and limits

- The threshold at FA:5E6A admits the additional sources through 2DC4. Sage has already checked the source bank, position and actor before the branch at 5E:EA09. The new target at 5E:EA36 uses four bytes of pinned Sage padding. It matches only 2DC4 and 2D9C with the observed widths.
- The existing Poison Fangs handler remains first. Its fallback at 6D:A846 now checks 32F6 from 15A6 and 3300 from 1597. Both require the original FD source, two cells and origin 0105. The existing 1597 Poison Fangs path stays intact.
- The lower reader branches at 6D:5404 and 5412 to 6D:5477. These branches follow the original FD bank check. The three admitted names require the exact source, origin, owner and width. All seven cases check event 0B3C and source length. New helpers and strips occupy verified mirror space in 6E:3500–3DFF and 6E:4100–46FF. The builder checks reference operands, existing event allocations and the intact previous readers and graphics.
- Other occurrences may still be Japanese. Rejected requests in the extended source interval or affected fallback paths can take additional master clocks, including a different owner using the same skill. The scope is the observed Yarmouth positions. The assisted suite measures the extra time independently of the paired controller results.

## Evidence

Snes9x ran two cold 54,350-frame openings. The standard battle and five continuations match byte for byte on recorded observations, including Feint, idle and both Defend returns. The two alternate continuations each have 4,109 captured pictures. Their 68 and 132 changed pictures are confined to the listed panels. The verifier checks the lettering, outline, margins, actor, position, original frame boundary and widened corners on every affected picture. Every other pixel matches.

The controller pairs agree on events, attacks, party, random cursor and outcomes. RAM digests differ on 675 and 854 samples respectively. Per-byte checks at 78 selected samples limit differences to drawing scratch, stack and the measured display buffers. Seven samples catch a graphics transfer at a different instruction. The following CPU and register samples agree again, including both ends of the replay. An early scratch candidate matched the isolated Mesen draws but changed the Matador exit. The corrected delays were selected using these controller comparisons.

Mesen loaded a known battle checkpoint to exercise 36 upper and 21 lower requests. Seven matched and the other fifty preserved the original draw buffers. The matched calls returned on the original scanline. Five preserved the exact master clock, Kick took two extra ticks and Soilfish took sixteen. Eighteen artificial rejections returned one scanline later in the same frame. The maximum delay was 1,122 master clocks. The prior active Warbat, Poison Fangs, Ultrasonic Wave, Lightspeed, Headsplitter and Brusque Slice calls returned at the original clock. All five additional [Narcissus](narcissus.md) palace tapes matched Jonquil exactly.

## Local replay

Use fresh destinations when recording. To check the existing observations run `PYTHONPATH=. python3 -B -m unittest tests.test_jonquil_battle`.

```python
from tools import jonquil_battle as v, jonquil_battle_check as c
base = v.j.read()
trial = v.apply(base)
# Fresh recordings only
# v.record(v.FINAL, base, trial)
# from tools import marigold_robin
# marigold_robin.palace(v.ROOT / 'prior/palace', trial)
c.publish()
```

For a combined comparison use `v.record(root, base, trial)` and `c.publish(root, base, trial, pins=c.PINS)`. The latter verifies the image against a guarded rebuild and writes the HTML and measurement file. Use `c.verify(root, base, trial)` to check the existing paired exports without writing.
