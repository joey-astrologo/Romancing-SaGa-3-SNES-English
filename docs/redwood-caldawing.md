# Caldawing in the lower battle panel

[Three controller comparisons](../work/redwood-actions/bird/index.html) · [Measurements](../work/redwood-actions/bird/results.json) · [Reader](../asm/redwood_caldawing.asm) · [Verifier](../tools/redwood_caldawing.py) · [Tests](../tests/test_redwood_caldawing.py)

This private experiment builds on [Peck and Crossbolt](redwood-actions.md). The game now prints Caldawing in the lower attacker panel when the original source is FD:1178, the actor is 1597, the panel origin is 1504 and the width is eight cells. The cartridge record and Steam enemy record 223 both identify ガルダウイング. Steam supplies the English spelling. The code leaves other names and the original encoded bytes in place.

The three comparison pictures come from ordinary Snes9x controller input from power-on. Monika’s eight-W opening shows Peck at frame 16,806 and Kick at 20,418. Khalid’s opening shows Peck at 14,883. Each pair differs only inside x32–127 and y167–182. Checks cover all 285 white pixels and 252 outline pixels. The 114-pixel interior leaves 31 clear pixels on the left and 32 on the right. Upper action titles remain identical.

## Recorded outcomes

| Controller path | Caldawing selections | Temporary renderer differences |
| --- | ---: | ---: |
| Sarah · Luna | 10 | 17 |
| Sarah · WWWWWWWW | 11 | 14 |
| Monika · Luna | 8 | 9 |
| Monika · WWWWWWWW | 7 | 9 |
| Ellen · Luna | 8 | 9 |
| Ellen · WWWWWWWW | 9 | 11 |
| Total | 53 | 69 |

The six name routes match on 214,590 recorded field and input samples and 174,000 overlapping battle samples through frame 36,999. These include party, bag, flags, map positions and RNG. All 69 diagnostic differences are within the renderer. The source advances by one byte at FD:1178 or FD:117C, and the origin temporarily moves from 1504 to 1506. The verifier requires the exact differences for each route.

The separate 76,480-frame Khalid replay matches all 49,129 opening trace rows, 19,699 army samples, 24,851 field samples, 6,684 boss samples, checkpoints and 54 scheduled screenshots. Eight assisted Julian item trials reproduce 54,517 samples and 40 complete 128 KiB work RAM snapshots.

## Rendering and timing

The FF:ECB6 dispatch uses four previously unused bytes at FF:ECFA–ECFD to jump to the new reader. Lower source addresses keep the existing path. The new reader occupies 5E:A540–A5AD and the two 224-byte strips occupy 5E:A600–A7BF. The builder checks the unused mirror against the original image and pins the existing Lobo and Faye code. It checks that the new addresses have no direct long references. Faye resumes at FF:ECD0 with both wait loops shortened by five iterations to cover the additional checks. Other high sources retain their previous destination. Unobserved higher sources can take extra time. The tests trace all 65,536 possible source values, the entire bank range and every actor, origin and width value independently.

The [Mesen probe](../tests/mesen/redwood_caldawing.lua) checks a Defend turn from a fixed checkpoint. One assisted comparison borrows Lobo’s turn for the Caldawing display arguments. It checks both strips at AC30 and AE30 and all surrounding bytes, along with the expected change to a saved interrupt return address at 09FA. A second recording keeps the normal Lobo and Faye calls. A third recording places Faye at 15B5 using the [existing fixture](../tests/mesen/dogwood_faye.lua). All three pairs match on their 2,800 state samples. The five measured name calls keep the same registers, stack depth, master clocks and video scanline. The ordinary Defend background at the end differs from the Peck and Crossbolt study. The native phases are pinned separately below.

| Probe | Actor | Entry clock | Return clock | Difference |
| --- | --- | ---: | ---: | ---: |
| Assisted Caldawing | 1597 | 3,818,397,550 | 3,818,932,960 | 0 |
| Faye after assisted name | 15A6 | 3,878,201,248 | 3,878,403,402 | 0 |
| Lobo | 1597 | 3,817,598,340 | 3,817,782,664 | 0 |
| Faye | 15A6 | 3,877,129,172 | 3,877,331,326 | 0 |
| Assisted third position for Faye | 15B5 | 3,877,129,172 | 3,877,331,498 | 0 |

An early trial put the timing adjustment before drawing. On Ellen’s eight-W route the first combat difference was the countdown at D001 on frame 26,588, followed by drift in the field return. The final version places the wait after both tile transfers. A regression test retains the earlier measurement as a negative example.

## Recheck

The parent starts with `82cc4234`. The new private trial is `9f42a9266837362d85dff43c74a28dd62c540a79aa7e662df1819e98b97d2f30`. Run `python3 -B -m unittest tests.test_redwood_caldawing tests.test_redwood_actions` or call the following functions.

```python
from tools import redwood_caldawing as bird

trial = bird.apply(bird.CART.read_bytes())
bird.verify()
bird.gallery()
```

The standalone check reuses the previous controller recordings from `work/redwood-actions/trial`. To run within a joined experiment supply the two cartridge byte strings to `bird.capture(folder, control, trial, workers=2)`, `bird.verify(folder, control, trial)` and `bird.gallery(folder, control, trial)`. Both sides are recorded again in that mode. The pair must differ only by the guarded name edits and checksum.

## Native Defend endpoint on Cinnamon

The first combined comparison found two additional animation phases in the final ancillary image. The normal Lobo and Faye test and the assisted third Faye position share this endpoint. They each use a separate fixed set of full image hashes from the assisted Caldawing turn.

The [timing observer](../tests/mesen/redwood_light.lua) recorded both placements on both cartridges twice, varying the first screenshot request by a frame. All eight recordings match on complete VRAM, sprite memory and palette at each of 27 sample times. Both cartridges reproduce the same four complete PNGs for requests on 13,197–13,200. The first and last hashes in that sequence were new. The two intermediate hashes were present on the private trial.

| Request frame | Full PNG hash prefix |
| ---: | --- |
| 13,197 | f46914c2 |
| 13,198 | 0e7f5009 |
| 13,199 | b4562485 |
| 13,200 | 9162a67b |

Use `files = tools.cinnamon.checked()`, then `bird.verify_light(bird.ROOT / "light", files["no-bird"], files["test"])`. The recorder `bird.capture_light` takes the same arguments with a fresh folder. Independent calls still require identical actor logs, clocks, panel captures and 2,800 state samples. A fresh timing study must observe every required phase on both cartridges.
