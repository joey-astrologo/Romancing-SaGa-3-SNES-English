# Holly · matching both routes into Loanne

[Forest comparison](../work/yew-caldawing/evidence/index.html) · [Ten more spells](../work/larch-magic/index.html) · [Joint measurements](../work/holly/paired/results.json) · [Integration](../tools/holly.py)

Holly is an intermediate build with SHA-256 `ad557b5ca9872325bc4de20c0e82b62614a80ae66d187b5dd4942715f8a7e6c0`. It joins the [Caldawing branch](yew-caldawing.md) and the [ten additional spell displays](larch-magic.md) with Larch. Both insertion orders must reproduce the same image. The shared portion of event 850 changes only for Khalid.

The first attempt to continue the Larch palace recording reached the gate with the original street fight still absent. Both cartridges produce a byte-identical emulator checkpoint at Loanne when the last forest button press matches. The five-frame change in the prior playthrough mattered. Two separate controller schedules cover the forest, including a slower read with three seconds between presses through camp entry.

The new full route uses the same last press on both versions. It holds Up for 560 frames to enter the gate, waits 16 frames and taps A for four of every 60 frames. After 3,000 frames it also holds Up on the following 11 frames of each interval. At elapsed frame 8,842 it lets the scene take over. Both full playthroughs start from power-on. The checkpoint was used to find a route. The assisted 17-name test takes a later checkpoint made within each trial.

The three battle returns are at 54,553, 58,633 and 60,013. Event 860 begins at 60,471. The greeting is captured at 60,751. The eight advances span 61,287–62,792. Control returns at 62,816. The full field recording and all palace pictures match between builds. The original [five-battle Larch run](larch.md) remains a separate test with its own inputs and timings.

Recheck locally with `python3 -B -m unittest tests.test_holly tests.test_yew_caldawing tests.test_yew_loanne tests.test_larch_magic`. For the complete measurements run `tools.holly.verify(tools.holly.ROOT / "paired")` from Python with the module imported.
