# Faye and Sylvan Dart in Hemlock

[21 visual comparisons](../work/hemlock/balanced/actions/index.html) · [Test results](../work/hemlock/balanced/actions/results.json) · [Joined verification](../tools/hemlock_actions.py) · [Faye](dogwood-faye.md) · [Sylvan Dart](dogwood-sylvan.md)

The verified cartridge is `cd009fe88f64276d37d97d235f51a859445b334560d8ee9756d6b065c29e6b45`. It combines Myules, the third enemy’s name and the early wait for Sylvan Dart. The two comparisons separate the title at the top from the name below the fairy.

* **Faye** uses a second cartridge made by restoring only the name changes in Hemlock. That control begins `5df6a0d8`. The action and town scenes stay intact. Three assisted item routes show the name in the third slot. The 20,276 battle and field samples and 15 full snapshots match. The 17 / 17 pixel margins are measured to the white strokes.
* **Sylvan Dart** compares all eight assisted item routes with the saved `465789b2` Faye trial. The Myules scenes are outside this route. The same 18 action draws appear with margins of 14 / 15. The 54,517 samples and 40 complete work RAM snapshots match. The actor comparisons above reuse three of these eight Hemlock recordings. The Monika wide-name replay also matches 35,900 rows of the trace, the compressed state stream and 37 pictures.

The separate Mesen probes substitute an actor and position or a source for the duration of a draw. The name returns at the same clock and Sylvan Dart returns two master clocks earlier on the same frame and scanline. Feint and the FD:35B2 fallback return at the same clock. Each assisted check compares 2,800 gameplay samples. The final screenshot of the name probe after the action catches different phases of the forest lighting. Both complete PNGs are pinned to pre-existing reference captures, one from the Dogwood gate control and one from the Faye control. The actor and action pictures in the gallery are from Snes9x and each matched pair changes only the expected lettering.

Run `python3 -B -m unittest tests.test_hemlock_actions`. To recheck the local files, use the following Python calls.

```python
from tools import hemlock_actions as h

image = (h.ROOT.parent / "test.sfc").read_bytes()
summary = h.verify(h.ROOT, image)
h.gallery(h.ROOT, image)
```

A fresh run uses `h.capture(fresh_folder, image)`. It starts one emulator at a time and reuses the paired action control in `work/dogwood-sylvan/control`. A new phase of the optional final background screenshot requires independent inspection.
