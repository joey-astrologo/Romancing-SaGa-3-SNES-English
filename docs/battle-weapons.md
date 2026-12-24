# First battle weapon panels

[Compare the weapon names in Mesen](../work/battle-weapons.html)

The opening command list sizes the frame to its **widest row**, including the techniques below the weapon. Longsword needs seven more pixels than the original panel offers. The next native width adds sixteen. Khamsin and Hand Axe fit their existing panels with the same Bold font.

| Name | Source | Weapon measurement, original → trial | Technique measurements | Original interior | Trial interior | Bold with outline |
|---|---|---|---|---|---|---|
| Khamsin | FD:0A78 | 5 → 5 | 3, 5, 5 | 82 px | 82 px | 44 px |
| Longsword | FD:02C0 | 2 → 4 | 3 | 50 px | 66 px | 57 px |
| Hand Axe | FD:0370 | 2 → 4 | 5 | 82 px | 82 px | 51 px |

## What changes

The width loop calls FE:B585 at C2:384B. The comparison at C2:384F keeps the maximum in direct page $80. FE:C1FF looks up a word in D7:E5E3, divides by sixteen and subtracts one. The observed maximums 3, 4 and 5 give table values $50, $70 and $90. In this layout the right border starts at x 80, 96 or 112. The interior starts at x 30. These observations apply to this layout only.

The [assembly](../asm/battle_weapons.asm) intercepts C2:384B and C2:380F. It checks row zero, an eight-byte item field and the bank and offset of the weapon. The draw path also checks the panel origin and minimum width. Other commands and techniques retain the original renderer. The original item records and common width table stay intact. Slot FF supplies Khamsin in this command list.

The [builder](../tools/battle_weapons.py) renders the three outlined Bold names as 2bpp tiles. It preserves the left border and the checkerboard behind the lettering. Each half is copied to the row starting at 7E:8A30 or 7E:8C30 before the game transfers the panel. The code uses FF:E100–E1FD and tile data uses FF:E200–E59F.

## Timing and checks

Drawing all three original names and then replacing their tiles delayed the Longsword row by one tick and changed later combat outcomes. Skipping all three original draws advanced Khamsin by one tick. The tested version directly stages Longsword and retains the original drawing pass for the other two weapons.

The [observer](../tests/mesen/battle_weapons.lua) records each measurement, draw start and completion. With the expanded preview as control, the combined shop and weapon preview matched all eight row completion ticks (10490–10493, 10562–10563, 10653–10654). All nine Tomahawk samples agreed through tick 12360, including Ellen switching from the wolf to the fairy, spending one WP and reducing the fairy from 88 to 7 HP. These are replay ticks. The test does not claim cycle equality.

The verifier checks the entire 1 KiB staging area around each replacement, both frame edges, all 226, 276 and 243 foreground pixels respectively, their outlines and the technique lettering below. The original run and combined preview both showed Khamsin when captured at tick 10505. The panel is only visible for about six ticks before targeting. New runs sample its center at tick 10503 to tolerate screen readback lag.

Run `python3 -B -m tools.battle_weapons` to compare an expanded control and the weapon trial in two fresh Mesen processes. For a combined image, `tools.battle_weapons.run(root, baseline, image)` records and checks both replays. Use `tools.battle_weapons.verify(root, image)` to check saved evidence again. The [unit tests](../tests/test_battle_weapons.py) cover tile decoding, the measured widths, occupied storage, changed callers, the checksum and neighboring WRAM.

These checks cover the first battle in Julian's opening. Other loadouts, other layouts and later encounters still need coverage. The technique and character names remain in Japanese.
