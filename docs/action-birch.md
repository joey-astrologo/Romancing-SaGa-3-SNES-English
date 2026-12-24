# Wider battle panels in Birch

[Compare the six turns](../work/birch-preview.html#turns) · [Willow’s display experiment](action-willow.md) · [Cartridge code](../asm/action_birch.asm) · [Frame checks](../tools/birch_panels.py)

Birch draws all five names that exceeded their panels in the two recorded solo Katarina fights. On the rooftop, Ultrasonic Wave appears twice. The original Japanese enemy skill data and the player skill record remain in place.

| Action | Address | Owner | Interior before → after | Bold with outline | Spare | Upload frame |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| [Lightning Pierce](../work/birch2/boss/menus6E6/action-1.png) | FD:3846 | 1597 | 32 → 88 | 87 | 1 | 8718 |
| [Deadly Fumes](../work/birch2/boss/menusA16/action-2.png) | FD:3828 | 15A6 | 64 → 80 | 73 | 7 | 9809 |
| [Tail Swipe](../work/birch2/boss/menusA16/action-3.png) | FD:3616 | 1597 | 32 → 64 | 55 | 9 | 10180 |
| [Ultrasonic Wave](../work/birch2/boss/menusA16/action-4.png) | FD:37A6 | 15A6 | 48 → 88 | 86 | 2 | 10635, [11505](../work/birch2/boss/menusA16/action-6.png) |
| [Mirage Blade](../work/birch2/boss/menusA16/action-8.png) | FD:28B0 | 153D | 48 → 80 | 69 | 11 | 12028 |

## Drawing and alignment

The [builder](../tools/action_birch.py) checks Japanese and English records by slot and verifies the original data, earlier renderer, hook and available space. The initial filter at FF:F072 uses the source pointer already stored by C2:CC76. Gaze, Windup and Spit Venom retain the Willow implementation. The five new records require the expected bank, position, owner and original cell count. All other sources continue to FE:AADA.

The original panel is ready when the game reaches C2:CC78. The new routine replaces the two interior rows at 7E:8440 and 7E:8640, including the right edge, and extends both horizontal borders at 7E:8240 and 7E:8840. Each of the longest labels uses 11 interior tiles. A twelfth tile would cover the corner. The code splits long strips over small available ROM regions. Each copy has a measured wait to retain the original draw and battle timing.

The separate right-hand alignment hook at C2:CC85 supplies five cells for the measured Mirage Blade case. The game computes FF78 instead of FF58, moving the left edge 32 pixels while preserving the right edge. The original text count stays at three. The recording checks the final anchor at C2:CCA4.

## A regression beyond the boss fights

The first dispatch saved and checked registers even for unrelated actions. Both bosses passed, but the Khalid route left the forest battle early at frame 21283. Removing only the new call at C2:CC78 restored the route. Removing only the alignment change or only the reward edits did not. An intermediate test passed that frame but differed again at frame 25787. This is why the [controller check](../tools/camp_birch.py) compares the entire route.

The new filter compares X against the eight known offsets before doing any register saves beyond the flags. The [fast-path test](../tests/test_birch.py) checks all eight branches and the immediate return to the native draw for every other source. The corrected cartridge matches the dialogue-only trial through the destination.

## How the results are checked

The [recorder](../tests/mesen/birch-boss.lua) reads the whole 2 KiB panel before and after each command. The verifier independently extends a copy of the original edges and compares all bytes, the final outline and ink, the four corners and every pixel outside the new frame. It also checks all ten enemy labels, the previous four translated actions, the target and command menus, the dialogue after battle and 126 action and HP records.

The [Gwayne](../tests/mesen/willow-windup.lua) and [rooftop](../tests/mesen/birch-video.lua) recordings compare all 64 KiB of video memory in 158 frame pairs. A changed action must reach video memory at byte 4000 on its original frame. No other differences are allowed for that frame. The tests inject an early upload, a late upload, a missing byte and a write just past the buffer. Each must fail.

Other positions and formations still need separate checks. The two [assisted fights](post-combat.md) and the ordinary forest routes cover the specific encounters described here.
