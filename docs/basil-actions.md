# Thomas’s battle actions

[Four controller comparisons](../work/basil-actions/index.html) · [Feint placement A/B](../work/basil-actions/feint.html) · [Builder and checks](../tools/basil_actions.py) · [New actor checks](../asm/basil_actions.asm)

The standalone trial compares Saffron timed A, SHA-256 `20b79fbe3bdb5ad5bb637c4f465c685d9175e5f9841a981a0932dfbc2a43b7af`, with `34160506531f41c21a0b1666f202f9d9fc8cea68129b40fe3aeed3b28f749e87`. All four examples occur on Thomas’s actual controller route. The labels match the SFC bytes and both Steam language records.

| Frame shown | Native name | Steam text | Steam table and slot | Source | Battle position | White margins |
| --- | --- | --- | --- | --- | --- | --- |
| 16,951 | なぎ払い | Knee Split | skills 16 | FD:2860 | 155B | 3 / 10 px |
| 17,176 | 影ぬい | Shadow Weave | skills 130 | FD:2CD4 | 1579 | 3 / 4 px |
| 24,163 | 影ぬい | Shadow Weave | skills 130 | FD:2CD4 | 154C | 3 / 4 px |
| 102,256 | フェイント | Feint | enemy_skills 78 | FD:34CC | 15B5 | 28 / 28 px |

The table distinguishes enemy actions from player techniques. The separate Feint in the player list uses FD:2B62. The upper name panel displays no exclamation mark. The lower Faye panel stays unchanged.

## Dispatch and space

[Linden’s four action panels](action-linden.md) already handle these names at other positions. Three former fallback jumps at CE:FFBA, D9:E15A and F9:02AA now check the additional actors and the original widths. The original exact source, bank FD and origin 0105 guards still run first. A failed check returns to ED:5EBD. The Shadow Weave right-alignment check extends to the other two actors, using the existing padding at FA:5810–581B. The new value FF78 instead of FF58 moves the left edge 32 pixels while keeping the right edge fixed. The action occupies 80 interior pixels.

The mirrored code and tiles fit within 5E:D800–DAFF. The builder checks mirror identity against the supplied original ROM, checks existing callers and data, rejects existing long references to the new addresses and validates the resulting image hash. It reuses the English Knee Split and Shadow Weave strips. The runtime preserves the original return value of Y and applies separate delays for each actor to reproduce the CPU phase measured from the real input tape.

Feint’s inherited 15A6 placement has 3 pixels of space on the left and 53 on the right. The new 15B5 placement moves its ink and outline 25 pixels right to give 28 pixels on each side. The default trial leaves the prior 15A6 placement alone. A separate version with `both=True`, SHA-256 `35180d3e91c725b4d7a0a3ff1ce4f5ff5ecb50b3ec09c7e85fce26a2370f08c1`, also changes the two earlier destinations at D9:E162 and D9:E16E and the 64-byte English strips at E6:CB5F and EB:E4A4. Those are [Rowan’s relocated strips](../tools/rowan_tables.py). This version went through the same assisted panel probes and a separate Desert Lance checkpoint using the normal 15A6 Feint, Bite and Shadow Weave sequence. It is a spacing study. Only the default version was used for the full Thomas and Khalid pair.

## What the checks cover

- The Snes9x power-on runs use the same controller tape for each cartridge. All 137,415 Thomas field samples agree on inputs, party, movement and money, including all 13 victory times and the 2,620-aurum endpoint. The 7,454 differing WRAM hashes correspond to title graphics, scratch registers, stack and the Shadow Weave scroll offset. The validator compares every differing byte, including the 32-pixel adjustment from 58 to 78 at 1920 and the affected 2580–25B4 table entries. Only two mid-draw interrupt samples differ in the Thomas action log.
- Of 7,780 sampled Thomas frames, exactly 136 change. Each title is visible for 34 frames. The tests verify all pixels outside the respective panel, measure the complete Bold masks including the outline and pin the paired frame and RAM hashes. The fight and palace records for Khalid agree, including 24,851 field records and 720 sampled screens and RAM packets.
- The [assisted Mesen test](../tests/mesen/basil_actions.lua) substitutes the recorded source and actor for three displays in each of four Defend runs. Each comparison checks 2,800 combat records, the register log, the alignment and the entire transferred window. The two Shadow Weave returns are 112 and 154 master clocks earlier at C2:CC7C. Both match exactly after alignment at C2:CCA4. Knee Split is 14 clocks later and the new Feint is 8 later or 4 earlier. All new draws finish on the same frame and scanline. An unrecognized Feint actor retains its Japanese graphic, taking up to 124 extra clocks and crossing a scanline once at the intermediate hook.
- The [moving light study](../tests/mesen/basil_light.lua) records full frames around the animation at the end of Defend. Four observed pictures for the bow sequence and the previously verified shorter sequence cover the possible screenshot phases. Desert Lance’s two pre-action screenshots can also differ in their moving background. Its before-action VRAM and sprite memory agree. The alternate’s clock logs match through frame 11,420, both Feint screenshots show the same 25-pixel shift, and the following Bite and Shadow Weave transfers agree.

## Separate leads

The same captures show untranslated Brusque Slice, Artful Slash and Id Break on Thomas’s route. Khalid has player Feint, Blunt Strike, and spoken panels for Demilune, Alarm and Lightspeed. These involve different sources or readers. None is included in this patch.

## Reproduction

Use a fresh private output directory for recording. Existing captures can be verified without launching the emulators.

```python
from tools import basil_actions as b
control = b.parent()
trial = b.apply(control)
b.replay(root, control, trial)
print(b.verify(root, control, trial, write=True))
```

The focused checks use `python3 -B -m unittest discover -s tests -p test_basil_actions.py`. The optional earlier-position comparison uses `b.verify_alternate()`.

## Basil with the Sinon farewell

The first integrated pair used the joint schedule. Both the control and the trial missed the jewel purchase and ended at event 8EC with 3,120 aurums. The first field-position difference from Saffron came at frame 115,609. The route check rejected the attempt even though the separate Khalid and Mesen comparisons passed.

The synchronized pair uses the English schedule from [Sinon](../tools/basil_sinon.py), which releases the button for ticks 113,339–113,341. Both sides reach event 531 with 2,620 aurums at frame 137,414. Control `fd845efd538015706897787ca09362f112f269e297335cdfce0f99fe16de1a72` and trial `7207fcf81dca9d0ee08c0ca7975b14c381a9eb5ea42168809e8474e30194d890` reproduce the standalone video and memory deltas.

```python
from tools import basil_actions as b
folder = b.r.WORK / "basil/synced"
control, trial = ((folder / f).read_bytes() for f in ("no_battle.sfc", "test.sfc"))
print(b.verify(folder / "combat", control, trial, joint="english"))
```

The [synchronized comparison](../work/basil/synced/combat/index.html) reproduces all four titles. The [verification results](../work/basil/synced/combat/results.json) also cover all twelve assisted draws and the unchanged Khalid route.
