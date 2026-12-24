# Combining eight battle items with the spell commands

[All eight comparisons](../work/ash/itemprobe/bothattacks/index.html) · [Two spells](../work/ash/itemprobe/bothattacks/proof/index.html) · [Verification record](../work/ash/itemprobe/bothattacks/report.json) · [Exit timing](../work/ash-roam/index.html) · [Tests](../tests/test_ash_items.py)

This private follow-up starts with [Ash](ash.md). It combines the [revised spell reader](ash-spells.md) with the [Cypress names](cypress.md). The full image SHA-256 is `2c3c6dadf91828431de7a8d61f421ed87467dc00ccb40f8a878dc8ec21e27e44`. The control for spell screenshots retains the item changes. The control for item screenshots retains the spells.

## Timing and drawing

The first combined revision `54e79ba2` passed both army battles but changed the return from using Celestial Dust. The scratch area at 7E:D0C0 differed at frame 13,509, a transfer at 7E:20A2 differed at 13,515 and the fade counter at 7E:D001 was already 4 instead of 5 by 13,652. The regression suite retains that evidence. The item-only combination with the old branch changed Khalid’s army replay. Replacing just the C2:065B resolver with the control restored that route but dropped the tested item drawing path.

The [new action branch](../asm/item_attack.asm) tests the two attack records FD:02B0 and FD:02B8 after the Faerie Stone check. Neither can match the lower potion renderers. Skip those redundant checks, restore the original accumulator and status, and go directly to FA:5E20 for the native transfer. The caller still draws the English name. All other pointers retain the original fallback. The builder checks the retained 460 bytes of the earlier handler and the 18 additional mirror bytes before inserting the new 478-byte version.

## Evidence

* Snes9x matched the recorded first fights and returns on all eight assisted item routes. There are 54,517 state samples and 104 screenshot pairs. None require a shifted return. The separate Julian and Khalid opening checks matched 40,180 samples and 22 supply changes. Both army battles matched on 18,347 full work RAM hashes.
* In Mesen, 988 files matched the Gwayne controls. The 33 selected item panels include 31 entire matching frames and two moving backgrounds checked on their exact lettering and outlines. Squall and Water of Life passed 5,600 paired frames. The two other boss comparisons retained all seven Doppelslasher calls. Water of Life and the eight equipped items use assisted setups.
* Later field movement is evaluated separately. Each timing is measured from the final B press. The analysis verifies all party and inventory bytes except the clock once an encounter begins. It also checks the clock, event, coordinates and battle random cursor before contact. Any detected combat reload must follow the transition by 28 frames. The control uses the same English spells.

## Reproduction

Use a fresh directory with `--capture` to repeat a recording. The exit sweep uses separate cold boots and an in-memory menu checkpoint per item and build. Zero delay must reproduce the full original trace of the sampled fields.

```sh
python3 -B -m tools.ash_items --recheck work/ash/itemprobe/bothattacks
python3 -B -m tools.ash_exit_report --recheck work/ash-roam
PYTHONPATH=.:tests python3 -B -m unittest test_ash_items test_ash_roam
```
