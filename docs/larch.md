# Larch · private 8 MiB trial

[Before and after](../work/larch/full/index.html) · [Trial cartridge](../work/larch-hardware/RS3-Larch-ExHiROM.sfc) · [Measurements](../work/larch/full/results.json) · [Code](../tools/larch.py) · [Regression tests](../tests/test_larch.py)

The SHA-256 of the test cartridge is `f35a29351c7f0e08aed11466bec3b92d6ce537f9d6db0e0a091c3d3222855df6`. The [standard Juniper cartridge and IPS](preview-juniper.md) stay at 4 MiB during expanded hardware testing. The project is a partial translation. Keep this image and all source material private.

## What to try

* On Julian’s route, read the [forest thought bubble](yew-rumors.md) after the first battles. Try a new name with Ellen, Sarah or Monika. Their version has an extra pause. Steam supplies both versions.
* On Khalid’s route, continue past both army battles into [Loanne Palace](yew-loanne.md). The test follows five more fights to Katarina's greeting. It checks all nine English windows, eight button advances, four live names, 17 assisted name variants and the return to control. The related event 414, Khalid’s earlier Caldawing exchange and the [second army report](army-sitrep.md) still have Japanese.
* Open Equipment with Thomas and inspect the [seven attributes](yew-equipment.md), [two defenses and weapon and school levels](yew-defense.md). Try switching characters and using items. The [combined screens](larch-menus.md) retained all 12,481 sampled states and 589 full video memory snapshots from the approved-spacing trial. In the earlier comparison to the wider numbers, one input check occurred a scanline earlier in the same frame. No action or visible timing changed.
* Thomas has [six more English spell displays](yew-magic.md), bringing this build to 11 of the [42 catalogued spells](yew-spells.md). Verification used substituted commands in Thomas's first slot and separate fixtures with 0, 6 and 99 MP. The 18 pairs matched across 17,715 sampled frames. The previous five spells also passed. Some command backgrounds move independently beneath the translucent panel. An additional [ten spells](larch-magic.md) are in a separate trial.

## Timing and outcome checks

The ordinary-input forest route matches all 22 inventory grants and final screens for Julian and Khalid. The [inspection recordings](yew-rumors.md) use longer holds. In six ordinary custom-name playthroughs the new pauses move the start and exit of camp by 31 frames for Monika with Luna and Sarah with eight W’s. Supplies start 30 frames later on those two routes. All other starts and exits match. The event sequence, party changes and random cursor progression agree throughout. All 64 assisted joins have five-pixel gaps.

Both army battles match across 18,347 memory samples. A separate recording continues to the palace and agrees with the checked palace route through 11,510 more samples. The eight forest items match through their first battles, menu entries and returns. Later movement varies. Among 128 paired menu exits, 62 contacts came earlier and 62 later. Neither side had contact in four pairs. The control is the previous eight-item trial, which reproduces Yew's recorded outcomes at the original delay. These timings share starting states. Do not infer a game-wide encounter rate.

The three emulator cores passed 12 boots, nine save writes, 27 reloads, 171 save screens, six multi-file restarts and six name imports. The directory checks cover 3,072 entries and 473,605 cursor probes. Physical validation is still pending. On an FXPak Pro, use an independent save, try the keyboard and both gender lists, check camp and menu text, then save and reload from power off.

A [second timing study](../work/larch/split/results.json) varied both presses on Yew and Larch. Balm led to 61 contacts on each image in 120 trials. Depetrifier led to 77 on Yew and 73 on Larch. The small schedule showed a much larger difference for these two items. Both schedules share checkpoints and some inputs. Continue testing other maps and initial states.

## Reproduction

The combined test reuses the pinned menu evidence from [Larch menus](larch-menus.md). The separate forest, palace and spell comparisons provide the controls. The first command rechecks the recorded runs and verifies the private cartridge. The second requires an unused folder.

```sh
python3 -B -m tools.larch --recheck work/larch/full --stage
python3 -B -m tools.larch --capture work/larch/repeat
python3 -B -m unittest tests.test_larch tests.test_larch_menus tests.test_yew_rumors
```
