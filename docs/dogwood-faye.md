# Faye in the third enemy slot

[Actual forest captures](../work/dogwood-faye/index.html) · [Measurements](../work/dogwood-faye/results.json) · [Guard and checks](../tools/dogwood_faye.py) · [Assembly](../asm/dogwood_faye.asm)

This private trial changes the name under the attacker. The upper command stays the same. In particular, the two Japanese Sylvan Dart panels in this gallery are separate from the name reader.

The parent is the Dogwood gate image `ab737b8036d33a8e206a87a1de3a90644c030bd69e06dfb83bc0f5e89afbb178`. The standalone result is `465789b2d0666f0cf8d5ab4439e9d7c35237a391297781add7305939d2a2a95f`. Neither the earlier Dogwood trials nor the parent changed.

The original source FD:1200 matches Steam enemies record 240, フェイ → Faye. The upper and lower enemies share one spelling. The existing Spruce route handles the second enemy at 190B. The third enemy has actor 15B5, position 0A0B and four cells. The new code requires all of those values plus the correct bank and source. In every screenshot the 24-pixel word occupies columns 81 through 104 in the interior spanning 64 through 121. Each side has 17 clear columns before the white strokes.

| Assisted item | Action | Name frame | State samples | Final frame |
| --- | --- | ---: | ---: | ---: |
| 5 | Wind Dart | 11194 | 5,770 | 15069 |
| 0 | Sylvan Dart | 10890 | 7,658 | 16957 |
| 6 | Sylvan Dart | 10890 | 6,848 | 16147 |

Each Snes9x pair uses the existing item setup at frame 9600. The game chooses the attacks. The 20,276 paired samples match across party, battle commands, random cursor, event, inventory, coordinates and the 4 KiB field block. Fifteen full work RAM captures also match after returning to the field. The test compares each Bold stroke and outline, the rest of the full scene, the other screenshots and all per-frame draw probes.

A separate [Mesen timing probe](../tests/mesen/dogwood_faye.lua) substitutes the observed origin and actor during a single FD:1200 name draw and restores them at the return. It leaves the original window in place. Consequently the gallery uses only the Snes9x screens for placement. Both Mesen draws take 202,326 master clocks. The registers, 256 direct-page bytes, command uploads and 2,800 state samples match. Only the expected name rows change in the 14 KiB staging buffer.

## Storage and limits

FF:ECDF changes the branch offset for the unmatched Faye position. The four bytes at FF:ECF6 follow the Spruce handler's terminal long jump and were FF in the parent. There is no direct FF:ECF6 pointer in that image. No use of this padding appeared in the tested encounters. The 96-byte copy at 5E:6C20 occupies a verified mirror. It reuses the two existing Bold rows and changes the destinations to 9690 and 9890. The delay loop runs 1,065 times. SHA checks cover the reader, timing routine, mirror and whole input.

The tests step the assembled branches for all actor IDs at both known positions and compare fallback targets on other sources, banks and positions. Additional Faye positions can take extra time on the fallback path. These captures establish behavior for the named routes only.

Run `python3 -B -m unittest tests.test_dogwood_faye`. To collect a fresh set locally, use a new private folder.

```python
from tools import dogwood_faye as f
path = f.ROOT / "repeat"
f.capture(path)
f.gallery(path)
```
