# Three more spell commands

[Paired command and announcement frames](../work/ash-actions/proof/index.html) · [Results](../work/ash-actions/report.json) · [Earlier two spells](ash-spells.md)

Thomas’s normal Squall run on the [Ash follow-up](ash-spells.md) already showed English for every observed command row. Three assisted first turns exposed additional Japanese labels that fit the original windows and reached a real cast. The exact Steam names now appear on both command and speech surfaces in this private trial.

| Name | Japanese record | SFC ID | Steam skills ID | MP used | Name draw | Victory read |
| --- | --- | --- | ---: | ---: | --- | ---: |
| Wind Dart | FD:2E64 ウインドダート | AA | 171 | 1 | 11386–11387 | 11946 |
| Air Slash | FD:2EAA エアスラッシュ | B1 | 178 | 1 | 11386–11387 | 11946 |
| Libation | FD:2F4A 神秘の水 | C1 | 194 | 3 | 11559 | 12275 |

## Evidence and limits

Each cartridge boots through the ordinary controller route. At frame 10400 Mesen saves that cartridge’s own checkpoint. On each assisted branch the test script changes the temporary spell list entry written by FE:D6DF to 7E:14E2 at 10516. No persistent skill, MP, status or enemy record is changed by the observer. The game handles selection and combat. All command captures use frame 10597, after the native menu finishes sliding into place. The name frames are sampled 18 frames after the name draw returns.

The experiment covers Thomas in the observed opening position. It does not establish natural acquisition, other party positions or how much a restorative spell would heal. Water Column, Sparkling Mist and Lunar Light displayed in the exploration, then reached victory without the requested cast on this schedule. They stay outside the patch. A full command catalog still requires additional routes.

The seven-cell native windows retain extra space after Wind Dart and Air Slash. The names use Bold at the same left edge as other commands. Their announcements move the punctuation left one native step. Libation keeps the four-cell command and the original punctuation position. All three use the game’s own exclamation mark and leave exactly three clear pixel columns before it. The test compares all speech pixels, opaque menu lettering and outlines, surrounding labels and costs, and complete 12 KiB staging snapshots. The animated backdrop under translucent menu tiles can differ.

Across the three new branches, the controller-only Squall run and the assisted Water of Life branch, 14,000 paired Mesen samples matched. The game spent the same MP and reached identical victory outcomes. Two observed stored cursor values change by two units for Wind Dart and Air Slash, with the second retained until the next draw resets it. The tests check each occurrence. Separate Snes9x recordings also matched the parent army route, including 18,347 battle samples. The eight extended forest routes matched all 54,517 samples and 104 screenshots, including later roaming.

## Cartridge and recheck

The source is `fc79fea6c0971fc65530e4a3dce7e0a74cc95b7c5d10342804cf4d69a278e980`. The private trial is `76fb1c2e42a34870fd80ed3ff95d553b765c27875c540869861bb0fef71e07e9`. The only edited ranges before checksums are `5B:5086–508D`, `5B:5384–538B` and `5B:5800–629F`. The new reader checks the original slot, formation position and dimensions, and hands other cases back to their earlier handlers. It does not touch the game’s combat routines, WRAM allocation or item hooks.

Run `python3 -B -m unittest tests.test_ash_actions`. The private data and captures are required for the integration cases. The local check below revalidates both emulator suites.

```python
from tools import ash_actions as actions

base = actions.CART.read_bytes()
image = actions.apply(base)
print(actions.verify(actions.ROOT / "proof", base, image))
print(actions.verify_follow(actions.ROOT))
```

To collect fresh recordings, choose an unused folder under `work/ash-actions`, call `actions.replay(folder / "proof", base, image)`, `actions.gallery(folder / "proof", base, image)` and `actions.follow(folder, image)`, then run the checks with that folder.
