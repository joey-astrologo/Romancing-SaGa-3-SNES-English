# Out of the palace

[Before and after](../work/larkspur-forest/48b51b53/index.html) · [Script builder](../tools/larkspur_forest.py) · [Paired checks](../tools/larkspur_forest_check.py)

This private layer on [Monika’s quarters](larkspur-quarters.md) adds five Steam lines. It completes the visible forest conversation in 49F and Julian’s cave entrance in 4A1. The earlier 49F translation already covered Steam 47065, 47074 and 47087. Those three stay in the original wording, including the short timed reaction. The native shout at the end and the other caller’s 4A0 scene remain outside this patch.

| Steam | Event | Wording and layout |
| --- | --- | --- |
| 47038 | 49F | Keep the question mark with Julian’s name on the middle row. The row advances at most 154 pixels. |
| 47048 | 49F | The two rows advance 123 and 122 pixels. |
| 47057 | 49F | Keep the name and ellipsis together, then the question on a new row. |
| 47182 | 4A1 | “Lady Monika!” advances 69 pixels in five blocks. |
| 47194 | 4A1 | Break before “about this cave.” to fit the original window. |

Review the middle line of 47038 with a short name during polishing. The two native branches use the same proportional Bold font. On Julian’s route, 33 30 CC tests for the Julian lead before each of the two substitutions. The 4E skips select either the live name at the keyboard width or the fixed Steam name Julian. On the alternate route, a character named Luna still calls the young man Julian. Both control paths took the expected branch at every tested name length.

## Controller evidence

The first pair resumes an ordinary Julian walk from the palace door with no state edits. Four more use the same state with only his keyboard name changed. The three Monika checks assign 422 to the speaker instead of 432, set the Monika role in F482 and F485, and replace the lead ID and name. These are alternate caller tests in the same room. They do not establish a natural route through Monika’s opening.

| Path | Enter 49F | Follow-up | Control returns |
| --- | ---: | --- | ---: |
| Julian, 43B | 137,957 | 4A1 at 139,710 | 140,601 in map 131 |
| Monika fixture, 423 | 139,219 | 4A0 at 140,990 | 142,386 in map 133, followed by movement |

Snes9x compares 32,575 samples per side and 42 full sets of letters including retained replies. The controller, party data, RNG, clock, funds, position and active status agree throughout. The original name lookup runs one stack frame deeper in the native WRAM substitution. Every frame of the retained 49F tail uses the old script offset plus the relocation distance. All exit pictures match exactly.

An earlier 4A1 trial wrote the cave flag three ticks late. The final version issues 36 50 01 on 140,180, before the last three text blocks. F492 changes by 140,181 on both images. The final English cursor settles at 140,184, three ticks after the Japanese cursor. This can change the blinking arrow on the paired cave picture. Both recordings advance on 140,595.

## Storage and replay

The input hash starts with 07f8d794 and the independent SHA-256 is 48b51b5312755262f1610d0f77cb384d92a3221626c17d3e8fa4f0ccf9fea01a. The original 44:7C95–7DBE and its 21 bitmap entries are guarded and untouched. The replacement uses 75:7488–7738, followed by 4A1 at 75:7739–77A9 and bitmap bytes 74:BAE1–BB45. All 104 marked blocks, including the 21 copied blocks, execute across the two routes. Mesen verifies all 3,072 selectors and 74,184 Cosmos probes.

Run `python3 -B -m unittest discover -s tests -p test_larkspur_forest.py` or repeat in a fresh directory with the original quarters state available.

```python
from tools import larkspur_forest_check as c
root = c.s.ROOT/'repeat'
base = c.s.parent()
c.u.paired(root/'journey',base,c.s.build(base))
c.probes(root,record=True)
print(c.verify(root))
with (root/'index.html').open('x') as report:
    report.write(c.gallery(root))
```

For an integrated image use `c.u.record(folder,cart)` and `c.joined(folder,cart,digest)` to compare the full traces and all pictures with the private trial. Verify the earlier quarters-only visits on an image without the forest layer, since their recorded continuation still uses bank 44.
