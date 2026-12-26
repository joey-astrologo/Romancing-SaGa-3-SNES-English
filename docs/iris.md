# The victory speech on Katarina’s route

[Before and after](../work/iris-rescue/final/index.html) · [Name edits](../work/iris-rescue/final/index.html#live) · [Measurements](../work/iris-rescue/final/results.json) · [Equipment](poppy.md)

The direct B59 speech on Khalid’s route keeps the name return at D51D. When event 412 calls B59 after the rescue, the speech uses D522. Looking up the first return drew Japanese instead of the English names. It also drew Sarah twice before the last English fragment. Iris reuses the existing name masks and punctuation in that second case. The total stays at 589 Steam records across 214 scripts.

## Reader

The branch at 55:5F43 now goes to 55:5EF0 when the B63 check misses. The new code only accepts B59 at depth two with bank 55, exclusive end 5B6F, one of the first five return addresses, matching length and matching first and last glyph pairs. The continuation at 55:6150–6178 rejoins the existing mask copy at 55:603F. Sarah’s last character skips the second, keyboard-only call by advancing D522 twice. The directory, script, masks and player data stay intact.

The first trial changed the Myules encounter enough that the recorded input missed the ferry. The final version keeps the B63 path intact and uses absolute addressing for both loads of the name end. The original controller schedule reaches the Pidona inn again without any changes to the encounter logic.

## Snes9x checks

* Three paired routes from power-on cover 105,210 frames per build. All 18 English speech captures match the Bold foreground, including the prior lines after scrolling. Each name still holds for 36 frames. Sarah’s hold and the next pause begin four frames earlier. Both versions take the same A press.
* The original 34,700-frame walk meets Tatyana at 19,651 and ends in 882 at the Pidona inn. The right cabinet walk meets her at 21,987. On both routes every position, event, activity flag and party sample agrees. The active script address and depth differ briefly when skipping Sarah’s duplicate lookup. The full memory hashes can still differ.
* On the left cabinet walk, first contact moves from 20,583 to 20,945. The same events run in order and the party, inventory, flags and position agree at the end. This route has no claim of matching town movement.
* A 4,578-frame replay from Khalid’s Cumin checkpoint and nine assisted player edits reproduce the control logs and images. They cover all five characters, including one-letter and eight-letter replacements for Sarah. These checks start in the palace and bypass name entry.

The private trial SHA-256 is `645a748caea76701d1f5ad19285e3f345ccd84b0bf6ea0142934b6c69989ff6f`. It retains Sorrel’s two provisional layouts. Hardware remains untested for this trial.

Run `python3 -B -m tools.iris_check` to verify the recordings and rebuild the gallery. Run `python3 -B -m unittest tests.test_iris` for the regression suite. To repeat with a fresh directory and the retained Poppy controls, use the following.

```python
from tools import iris
root = iris.ROOT / "replay"
iris.record(root)
iris.town(root)
iris.direct(root)
```
