# Faye and Lobo during attacks

[Compare lower names](../work/spruce-preview.html#actors) · [Rendering code](../asm/enemy_spruce.asm) · [Verifier](../tools/spruce_cases.py)

The target selection and the lower box that identifies the attacker use separate drawing routines. Spruce reuses the target menu’s Bold graphics for both enemies. The new branch comes after the two [boss checks](enemy-willow.md) and leaves the native fallback in place. The four fragments occupy 248 bytes. Neither enemy record changes.

| Attacker | Upper action | Record | Ink origin | Settled frames |
| --- | --- | --- | --- | --- |
| [Faye](../work/spruce3/cases/trial/10/10980.png) | Feint | FD:1200 | 80, 199 | 10980, 10990 |
| [Lobo](../work/spruce3/cases/trial/10/11112.png) | Bite | FD:0B80 | 88, 143 | 11112, 11120 |

Each name spans 26 pixels. The routine clears one tile on the left and replaces the next four tiles in each row. The original window and attack coordinates stay fixed. The [observer](../tests/mesen/enemy_spruce.lua) records the draw and its return in five party formations.

- Reconstruct the ten 14 KiB staging buffers at return. Check twenty full video memory images and screenshots against the expected Bold ink and outline. Reject any change outside the label rectangle.
- Compare the three upper actions per battle at entry, draw and return. The maximum difference in the sampled master clocks was 12. No sampled draw moved to another frame.
- Pin both values of the interrupt return address at $09FA–09FB for each Lobo draw. The interrupt arrives at different instructions during the replacement. Every other direct page byte must match. Check sprites, party values and settled video memory after the boxes close.

These tests cover the five opening forest configurations. Other enemies and turns still need their own evidence.
