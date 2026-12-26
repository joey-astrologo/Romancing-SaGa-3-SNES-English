# Returning for the missing companion

[Before and after](../work/larkspur-warning/354cbe04/index.html) · [Script assembly](../tools/larkspur_warning.py) · [Controller tapes](../tools/larkspur_warning_run.py) · [Checks](../tools/larkspur_warning_check.py)

The parent is [Shipwreck](larkspur-shipwreck.md) 217742a4. The independent SHA-256 is `354cbe0486830f7e4aa5e0f6ca8107dc7f062679a2459af6bd92ee037e19932e`. Two provisional Steam lines fill previously empty selectors.

| Lead | Script | Steam | Bank 73, end exclusive | Advance | Back in control |
| --- | --- | --- | --- | --- | --- |
| Julian | 4BC | 48441 | 3778–37C8 | A | 159,435 |
| Monika | 4BD | 48452 | 37C9–37ED | B | 168,654 |

The player tries to leave by the central stair without the companion. The original 4BB checks route Julian to the warning about Monika and Monika to the question about Julian. The caller, pause, exit and movement commands remain unchanged. These two references use the absent passenger’s normal English name. The two additional tests change only the active player’s name to Luna, preserving the native Japanese and English companion pictures exactly. The [reunion conversations](larkspur-storm.md) that address the player still use live names.

Julian reaches the stair on controller input from the cargo scene. Monika starts from the previous cave role setup. Neither warning uses the assisted battle. All four visits show the same event activity, coordinates, money, party block, clock, RNG pointer and field picture across both revisions. The extra native name lookups use the original temporary name stack. Both warnings retain the manual pause. Its first sample moves from 159,188 to 159,190 on Julian’s route and from 168,403 to 168,401 on Monika’s. For polish, Julian’s 221-pixel line breaks at the exclamation point, leaving two lines of 69 and 149 pixels and keeping the original Steam em dash.

All 21 marks execute in the 6,762 paired frames. The CPU proof checks 147,912 decisions and 3,072 selectors, with 1,799 marks in bank 73 and 7,069 previous-bank marks. Run `python3 -B -m unittest discover -s tests -p test_larkspur_warning.py`. For a fresh joined run use `tools.larkspur_warning_run.record(folder, cart)` and `tools.larkspur_warning_check.joined(folder, cart, digest)`. The independent pair uses `control` and `trial` for the stock routes, plus the same two under `luna` with `larkspur_warning_run.edited`. The trial probe runs via `larkspur_pool_run.probe(root/'routing', cart)`.
