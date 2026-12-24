# Ellen earns Axe/Club level 2

In Julian’s controller-only opening, **Ellen gains one Axe/Club level** after the first forest victory. Khalid also gains six maximum HP. Both awards occur on the same frames in Spruce and Alder. The text for Ellen changes in Alder.

| Spruce, frame 12467 | Alder, frame 12467 |
| --- | --- |
| ![Spruce Japanese skill message](../work/alder1/natural-skill/control/12467.png) | ![Alder Axe/Club Up!](../work/alder1/natural-skill/trial/12467.png) |

The game draws the skill message on frame 12460 and the [observer](../tests/mesen/gain_alder_natural.lua) saves the visible window seven frames later. The Bold label uses 72 pixels, leaving exactly 36 pixels of plain fill on each side. The [verifier](../tools/gain_alder_natural.py) checks both rows of staged tiles, all video and sprite memory, every text pixel and the unchanged scene around it.

## Identifying the winner

The opening protagonist, battle slot and character ID serve different purposes. Battle record `7E:2380` is the third slot, with ID `01`. The [default names](../tools/party_names.py) map that ID to Ellen, whose Japanese name starts at `FD:1488`. Her field record begins at `7E:F080`. The party order here is Khalid, Julian, Ellen, Sarah and Thomas. Both the [Spruce](gain-spruce.md) and [Alder](gain-alder.md) assisted reports now use the same character IDs.

At frame 12365 both opponents have zero HP. During Ellen’s growth check at 12420 her use mask is `4000` and her Axe/Club level is 1. The random draw returns `12` hexadecimal, or 18, at index `03DD`. Adding one gives 19, below the candidate threshold of 50. The level increments to 2. The label selector is 1, with the prefix at `FD:9A1A` and the common ending at `FD:9A5E`. Growth finishes on frame 12485. The [Spruce trace](../work/alder1/natural-skill/control/growth.tsv) and [Alder trace](../work/alder1/natural-skill/trial/growth.tsv) match through the final random index `03FF`.

The field resumes at event `804` on frame 12582. Checks on frames 12581, 12700 and 14000 confirm Ellen’s level 2 and Khalid’s increase from 170 to 176 maximum HP. Each snapshot compares 1,130 field bytes and 256 story flag bytes across cartridges.

## Scope and reproduction

The paired runs use Julian’s normal compatibility inputs, the existing Mesen power-on state, the standard startup RAM pattern and blank FF SRAM. The observer wraps the compatibility hooks with inventory watching enabled. It never changes game memory, loads an additional state or supplies buttons. Each run’s event, dialogue window and storage logs match the independent compatibility recording for that cartridge. This tests one unassisted route. [The other skill windows](gain-alder.md) were exercised separately using assisted growth setups.

Run `python3 -B -m unittest discover -s tests -p test_gain_alder_natural.py` for the actor mapping and state checks. To recheck the recorded pair, use the local Spruce and Alder trials.

```python
from tools import gain_alder_natural, regression as r

base = (r.WORK / "spruce3/test.sfc").read_bytes()
trial = (r.WORK / "alder1/test.sfc").read_bytes()
print(gain_alder_natural.verify(r.WORK / "alder1/natural-skill", base, trial))
```

Use `gain_alder_natural.replay` with a fresh output folder and the same two images to repeat both runs.
