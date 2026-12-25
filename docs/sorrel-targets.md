# Red target names on Sorrel

[Open the controller comparison](../work/sorrel-target-trial/proof/index.html) · [Replay results](../work/sorrel-target-trial/proof/results.json) · [Initial survey](sorrel-target-survey.md)

This private trial translates three enemy names when choosing whom to attack. It uses the original frames and the same left-aligned Bold text as the existing Lobo and Gwayne labels. Evil Ogre remains Japanese in this selector. Its 49-pixel English name would need a wider window.

| Steam enemy slot | SFC record | Bold name | Width | Thomas selections | Khalid selections |
| --- | --- | --- | ---: | ---: | ---: |
| 223 | FD:1178 | Caldawing | 53 px | 45 | 42 |
| 192 | FD:1080 | Archanoid | 53 px | 27 | 10 |
| 208 | FD:1100 | Helldiver | 47 px | 20 | 0 |

Eight of Khalid's Archanoid windows redraw once. The 144 windows therefore contain 152 draws. The [earlier survey](sorrel-target-survey.md) counted sampled pictures, so its totals use a different unit.

## Control and trial

- Sorrel AB begins `58a82016`. The trial SHA-256 is `b998a287fca5f39914dde12ec42c19ce40125193b9fd3d905e8603c14aec44ce`.
- The [builder](../tools/sorrel_targets.py) verifies the Japanese text bytes, the local Steam slots and both prior target routines. It checks bank 61 against its lower mirror and Japanese Rev 1, and checks for references, direct event entries and occupied data. It also requires the 32 bytes at ED:6070 to be empty in Sorrel and Rev 1. The old ED script pool moved during the [Aspen expansion](aspen-expansion.md). The current directory points 852 to 42:0000. The trial leaves the bytes at 44:6070 unchanged.
- The two-byte store at C2:44D6 used to write the low pointer immediately before the complete pointer replaced it. An immediate BIT keeps the accumulator intact and saves eight master clocks. PLX supplies the next flags. The call at C2:44DB is unchanged. Inside the earlier target routine, EA:4B50 now calls a 28-byte prefix at ED:6070.
- The prefix saves X and A at the same stack depth as the original. Sources outside pages 10 and 11 return to FE:AAEE before the native tile calculation. On those two pages the [selector](../asm/sorrel_targets.asm) also checks the bank, pointer, display mode, two-byte origin and measured width. Code and tiles use 61:8272 through 61:8D3F with gaps. No new work RAM is allocated.
- A match skips the first temporary kana, keeps the native drawing stack depth and returns through a local continuation. The continuation restores the count, applies two rows of tiles and resumes the previous targeting logic. The 224-byte and 192-byte rows end immediately before the original right border. The discarded first experiment nested an additional call and left stack differences through the end of both routes.

## Verification

Cold Snes9x runs use the same controller inputs in each pair. The verifier checks the complete recorded actor and random-cursor traces, map transitions, party, results, nine serialized CPU checkpoints and the full 6,684-frame palace boss ledger. The only changed draw fields are intermediate source pointers. All five before-and-after examples in the gallery come from these runs.

| Route | Compared pictures | Name changes | WRAM pairs | Stack only | Drawing and stack |
| --- | ---: | ---: | ---: | ---: | ---: |
| Thomas | 11,046 | 2,071 | 137,415 | 36,662 | 2,283 |
| Khalid | 5,979 | 1,454 | 44,550 | 4,994 | 532 |

The masks are checked against the Bold font ink and dark outline. Pixels outside the title area agree. The captures sample every frame around each selection and every 25 frames in the wider survey windows. The Thomas journey finishes at frame 137,415 and the Khalid run at 76,480.

Each of 181,965 full memory samples keeps the original digest, a digest excluding 1F00–1F7F and a copy of those stack bytes. This operation reads a copy of WRAM. The verifier pairs each entry with the original field or army ledger and checks the exact digests of both complete recordings. Where the second hashes differ, it requires the captured full WRAM bytes, checks the frame range and restricts changes to the title buffer, temporary glyph and cursor registers, saved interrupt address and stack. Old stack data remains after some selections. The stack-only differences lie within 1F1D–1F3A and disappear before both runs end. All nine CPU checkpoints and both final raw WRAM samples agree byte for byte.

The [Mesen probe](../tests/mesen/sorrel_targets.lua) restores the same checkpoint for 20 assisted draws. It changes the displayed source or a guard input. It compares the full 1,024-byte tile buffer, direct page and CPU return registers including SP. All 17 fallbacks match at the original return clock, including Lobo, Faye, both earlier bosses, Evil Ogre, unrelated names, other origins, widths, banks and display modes. The internal EA:4B50 entry can occur earlier, including one preceding scanline in an assisted case. All return frames and scanlines agree. The three English draws return at +16, −6 and +30 master clocks respectively. Their interrupted instruction addresses differ and are pinned separately. The results cover these emulator recordings only.

## Local replay

The local Steam database, survey and emulator fixtures are required. Recheck the saved results with the following.

```python
from tools import sorrel_targets as t
control = t.parent()
trial = t.apply(control)
report = t.verify(t.ROOT_PROOF, control, trial)
```

To record fresh evidence use a new directory with `t.replay(root, control, trial)` followed by `t.verify(root, control, trial, write=True)`. Verification pins the Sorrel pair. A later combined image needs its own paired evidence. Run the focused checks with `PYTHONPATH=. python3 -B -m unittest tests.test_sorrel_targets tests.test_sorrel_target_survey`.
