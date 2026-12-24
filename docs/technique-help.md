# Khalid’s techniques

[View the paired screens](../work/technique-help.html) · [Tomahawk](tomahawk.md) · [First battle commands](battle-techniques.md)

In Julian’s opening, open the menu after the first battle and select Khalid’s techniques. His equipped list shows **Parry**, **Artful Slash** and **Sweep**. **Demilune** appears in the battle commands for Khamsin. The game does not give it a help record.

| Technique | SFC skill in hex | Original help slot in decimal | English menu description |
|---|---|---|---|
| Parry | 0F | 12 | Defend with a sword. |
| Artful Slash | 11 | 14 | Feint with the first slash, then strike. |
| Sweep | 6E | 73 | Trip foes in the front row to stop their attacks. |
| Demilune | 1E | None | The game skips the help box. |

The names match the remaster. The descriptions are short English adaptations for the original line lengths. Parry has 112 pixels available. Artful Slash has 160 and 64, and Sweep has 160 and 128. The original writes 足ばらい for Sweep and the remaster writes 足払い. The linked records describe tripping enemies. The front-row wording follows the SFC help. This menu check does not verify Sweep’s targeting mechanics.

## Battle observations

Three branches start at a checkpoint before Khalid’s first command. All use controller input and the original equipment.

| Selection | Observed WP | Spoken name | Draw entry and return |
|---|---|---|---|
| Parry | 26 → 26 | No speech bubble on this turn | No call |
| Artful Slash | 26 → 24 | Artful Slash! | 11369 → 11370 |
| Demilune | 26 → 25 | Demilune! | 11385 → 11386 |

The [battle code](../asm/technique_help.asm) checks the record, bubble origin and width at C2:CC1A. It replaces only the two observed five-character label fields. The game draws the exclamation mark separately. The two English labels contain 314 and 247 foreground pixels. The name, HP, target and WP comparisons cover the observed turn. Other bubble positions still need testing.

## What the tests check

The [Mesen driver](../tests/mesen/technique_help.lua) boots the usual opening route with blank FF save RAM and selects Ellen’s Tomahawk. After the first victory it opens the menu, selects Khalid, visits all three entries and returns to Parry. A separate diagnostic restores a checkpoint just before opening the list. It changes only the third equipped technique byte at 7E:F239, from 6E to 1E. Demilune then appears in black with no help. This checks its name rendering and the original FF sentinel. The edit occurs only in the diagnostic emulator sessions.

The [verifier](../tools/technique_help.py) checks both cartridge hashes and reconstructs the trial from its control. In an integrated comparison, the control retains the other roster changes. The replay checks the following evidence.

- Ten paired 512 × 448 captures cover the list, each selected entry and the return to Parry in both the normal and diagnostic cases. The menu checker verifies the complete name and description masks. It also compares pixels outside the labels, including costs, icons and cursor. The first list screenshot can catch either of two reviewed walking poses. Only those exact portrait crops are accepted there.
- Sixteen 1,920-byte menu buffers and two 1,024-byte speech buffers are checked against their expected tile data, including untouched bytes. Names retain the original red or black selection colors. The two help text shades are preserved.
- Three paired command branches record 438 combat samples from tick 10550 to 12000. Actor, action, target, WP and both enemy HP values must agree at every sample. Speech entry, return and pixels outside the two names must agree. The original nine Tomahawk samples also remain in the opening route.

The menu hooks at C5:D7A3 and C5:DDA0 delegate unrelated rows to the existing Names handlers. Code and tables use C5:2F00–2FD0, D6:B200–B8DD, FF:F000–F071 and FF:F100–F37F. The menu packs 79 cell references into 50 distinct tiles. No source skill record or help lookup changes.

## Reproduce

Run `python3 -B -m unittest tests.test_technique_help` for the [offline tests](../tests/test_technique_help.py). Run `python3 -B -m tools.technique_help` for the paired Mesen runs and gallery. The standalone trial uses Names as the control and has SHA-256 `fd56bfcd7247220fce16ea4411c04e2ca5726d6c9fcef8d9bbd518599f914add`. For integrated runs `run(root, base, img)` captures both sides and `verify(root, base, img)` rechecks saved evidence.
