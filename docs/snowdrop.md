# Snowdrop · Original staff roll

[All 18 cards and Steam references](../work/snowdrop/index.html) · [12 tests](../work/snowdrop/tests.log) · [Verification](../work/snowdrop/verified.json)

The ending event AF1 calls the staff sequence with 17 1B at FC:B2AC. The routine at C2:FDB8 alternates 18 black cards with 17 battle scenes and a final logo. D7:ED18 points to lists of row IDs. They select 63 rows from FD:A800 and FD:A900, skipping IDs 53–58. The vertical positions remain at D7:ED8D. The game uses its own credit font. The [alignment check](../tools/staff_roll_check.py) compares all the active Japanese rows with the Japanese Steam staff list, including repeated roles, and recovers 156 different character codes. The character used for the final syllable of Koizumi’s given name also appears in Kenji Ito’s name. Steam distinguishes those two characters. The English spellings follow Steam.

The English uses the Original Staff records between 722 and 851. The original game gives no card to the remaster team. The separate end_credit_old script in the remaster contains placeholders. Names are set in title case. The last card breaks the combined English heading at the comma and before the ampersand. See the [editing log](editorial.md) for wording to revisit.

The [local reader](../asm/staff_roll.asm) uses the existing row index set up by EB:ED2E. It supplies 16-pixel blocks to the Mode 7 writer at EB:ED80. Four 8 × 8 tiles form each block. The longest card uses 47 blocks of the 63 available. Reserve the directory at 79:0780–087B, the tile ranges in tools.staff_roll.changes and the earlier Edelweiss reservations. The original Japanese records and the final logo data remain intact.

## Playback

The [Mesen replay](../tests/mesen/staff_roll.lua) redirects Julian’s opening to the last fade of AF1. Both recordings reach the logo. All 37,786 English foreground pixels match the Bold typesetting. The 180-frame hold and 30-frame fade into each battle remain intact. The lengths of all 17 battles match. Text drawing changes when a few transitions begin. The largest accumulated difference is 13 frames, and the final logo sample is at 14,791 versus 14,803. Animated effects can differ at the same point within a scene. The gallery includes the lightning example. The replay skips the story endings and does not exercise a natural final boss victory.

The separate [idle demonstration trace](../work/staffroll/demo/trace.tsv) on Edelweiss returned to 805 at 16,880. Samples show [battle](../work/staffroll/demo/9900.png), [army](../work/staffroll/demo/13500.png) and [title](../work/staffroll/demo/15600.png). No additional Japanese captions were visible in those samples. Check further idle variants during final play.

Run `python3 -B -m unittest tests.test_staff_roll tests.test_world_map tests.test_prologue` for the retained evidence. Run `python3 -B -m tools.snowdrop` to recompose from Edelweiss and verify the private IPS.
