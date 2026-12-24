# Evasion and status icons

[Compare the captures](../work/popup-outcomes.html) · [Battle checklist](battle-graphics.md) · [Earlier Blind and Confuse trials](popup-status.md)

The opening fight now covers **two successful Feint evasions**. Both move the target aside without drawing a word. The earlier display flag `40` also has a verified use. Artful Slash sets it for a decoy swing that draws Miss before the damaging hit.

## What distinguishes an evasion from a miss

All three Feint runs use the same queued enemy attack `4E` on the original party member. The game reads the associated evasion ID `E8` at `FE:21EE` on tick 11002. The learned-skill search at `FE:E853` walks eight slots from `22B7` through `22BE`. Numbers in tables are hexadecimal except replay ticks, damage and confusion levels.

| Run | Controlled input | What the game did |
|---|---|---|
| Control | Original skills and roll | Learning roll 24. Status byte 2285 became 02 and feedback flag 10 displayed スタン. |
| Equipped | Put E8 into the empty eighth slot 22BE before the turn | Found that slot and wrote action result 0400 on tick 11002. No stun or word. |
| Learn | Substitute 00 for roll 24 at the read ending at C2:C0F4 | Showed the lightbulb for 40 OAM ticks, learned E8 in the first empty slot 22BA and returned result 0400 on tick 11050. No stun or word. |

The observer reads the result word from WRAM `0F1E` at `C2:AA89`. Both successful cases have zero in the six feedback tests of `0F28`. OAM slot 17 follows the same sidestep in both runs, delayed by 48 ticks when learning. Its initial X is 160, its maximum is 192, and it returns to 160. The checker compares all 61 sampled positions, shapes and attributes. The first-time learning case controls the roll, so it establishes the game behavior after success without estimating its probability. Persistence after battle remains open.

For Artful Slash the test substitutes player action `11` for `01`. The game writes `40` at the callback PC `C2:C831` and `41` at `C2:9AFB`. The first pass shows Miss over the enemy on ticks 12917–12947. The next pass shows 179 damage on ticks 12963–12993. This matches the decoy described in remaster skill help 18. These tests provide no evidence of a separate word for remaster system entry 316. Other defensive skills remain to be checked.

## Graphics confirmed in combat

The icon block at file offsets `26F200–26F9FF` matches the bytes at VRAM `8000–87FF` while these icons are active. Each listed ID starts a 16 × 16 sprite. Individual 8 × 8 tiles are at offsets `0,1,10,11` relative to that ID. The checker reconstructs visible pixels using actual CGRAM and the 4-bit sprite layout.

| Observed trigger | OAM slot, decimal | Top-left IDs | Attribute | Visible result |
|---|---:|---|---|---|
| Sleep from Hypnosis 7C | 2 | 00, 02, 04 | 20 | White Zs |
| Feint evasion learned | 17 | 06, 08 | 34 | Flashing lightbulb |
| Gaze 92 | 2 | 0A, 0C, 0E | 28 | Red heart |
| Paralysis from Blunt Strike 37 | 2 | 20, 22, 24 | 20 | Yellow stars |
| Mesmerize 51, levels 1–3 | 2 | 20, 22, 24 | 28 | Red stars |

The red and yellow stars use the same tiles. Their palette index 3 is red (255, 0, 0) or yellow (189, 173, 0). These eleven confirmed sprite IDs contain symbols or conventional Zs. The trials leave all of them intact. IDs 26, 28, 2A, 2C and 2E in this block still need trigger identification.

Gaze `94` turned the character to stone. Reaper’s Scythe `8D` left the character incapacitated. Both changed the character pose, with no popup word in the sampled action. Poisonous Mist `A2` set `2286` to `40` on the center character and produced two simultaneous Miss labels on other party members. Recurring poison damage and recovery remain open.

## Confusion checks

The enemy skill trials replace the queued Feint ID at `15AE` before resolution. Mesmerize applies confusion with no damage and no word. For the second and third levels the observer seeds the previous level in `2286` before resolution. The game increments that byte and shows red stars at all three levels. For Id Break on the enemy the trials substitute skill `84` at `1545`, seed level 1, 2 or 3 in `2086` and substitute `00` for the secondary effect threshold `1D`. The game advances 1 to 2 and 2 to 3 and leaves 3 unchanged. All three show 49 damage without a separate word. The [earlier test](popup-status.md) covers 0 to 1. Effects on later commands, confusion recovery and alternate attacks remain open.

## Reproduce and verify

Run `python3 -m tools.popup_outcomes` with the standard Japanese Rev 1 ROM, Mesen and Pillow. The [checkpoint script](../tests/mesen/popup_outcome_checkpoint.lua) saves ticks 10600 and 12400 in a private opening replay. The [diagnostics](../tests/mesen/popup_outcomes.lua) resume fresh emulator processes one at a time. The [checker](../tools/popup_outcomes.py) records every input override and checks result flags, glyph sequences, status bytes, animation and pixels. The skill trials control combat inputs only. These captures do not imply that the party has all of these techniques in the normal opening.

Two independent checkpoint sets agreed byte for byte across 1,237 hardware captures and the combat logs of all 18 cases. The Artful Slash and Poisonous Mist replays also use the [temporary English artwork](popup-status.md). All 155 paired snapshots preserve OAM and palettes. In the 4 KiB video sample only the seven expected tiles change during their load windows. The third Blind glyph lies outside this region and has a separate check in the 8 KiB Blind trial. No playable build was edited.

For offline verification, pass the printed run folder to `python3 -m tools.popup_outcomes --recheck work/popup-outcome-ROW`. Run the [focused tests](../tests/test_popup_outcomes.py) with `python3 -m unittest discover -s tests -p 'test_popup*.py'`.
