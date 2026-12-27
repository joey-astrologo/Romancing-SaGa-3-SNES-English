# Meadowsweet · army training

[Comparison gallery](../work/meadowsweet/index.html) · [Verification](../work/meadowsweet/verified.json) · [Tests](../work/meadowsweet/tests.log)

The soldier interaction in AAC transfers to AAE when flag B3 is 1. Training has its own four options, guide and three cards. The menus and cards in Snowdrop were still Japanese. All eight records use Steam wording.

| Script | Steam lines | Display |
| --- | --- | --- |
| AAE | 18821, 18823, 18825, 18827 | Start Training, Training Prep, Training Guide, Standby |
| AAE | 18839 | Four manual pages. Steam adds a pause before the footmen. |
| AAF | 18863, 18877, 18891 | Goblins in the north, zombies in the south and the meeting point |

The original scripts remain intact. Selectors in the expanded directory address 73:1368 and 73:01C8 with the existing Bold renderer. The allocator now recognizes the four Oxalis selectors after checking the prologue code, data and directory against the original Oxalis layout. Other unknown banks still fail.

## Mesen checks

The fixture substitutes the soldier's script at Julian's first visible field line. Only the fixture writes flag nibbles and the active script addresses. The menu uses Down and A, and the guide uses one A press per page. All four choices dispatch on the Snowdrop frames. Training Prep calls AB0, Standby exits, and the four guide pages close normally. All 16,000 foreground pixels match across four menu states, four pages and three cards.

One replay advances past the first two battle commands without fighting and stops at the third. The resulting calls are 2, 3 and 4 at frames 1,678, 1,920 and 2,175. In a separate run the first battle starts normally. The image 300 frames in matches Snowdrop byte for byte. Check the natural encounter, player reading time and outcomes of all three fights during Phase 7.

The SFC wait consumes two frames per unit. The three English waits are 64, 63 and 70 units. The second card draws two frames slower. The third draws thirteen frames faster, so it also gets one inert step. The longer trial shifted the first battle by 96 frames and changed the right-hand sprites. That trial stays outside the build.

Use `python3 -B -m unittest tests.test_training tests.test_larkspur_pool tests.test_prologue` to check the build and captures. To regenerate in a fresh directory, set `tools.training.ROOT` to the new location in Python and call `training.capture(cart,[0,1,2,3,'battle'])` for Snowdrop and Meadowsweet. The Lua is in [training.lua](../tests/mesen/training.lua).

## Tank entrances

Steam lines 81526 and 81545 correspond to SFC events 5B4 and 5B5. Each calls 5B6 to check flags, then uses the normal battle opcode 19 with encounter 7A or 7B. The [assisted fixture](../tests/mesen/tank_scene.lua) starts at Julian’s first line with his party initialized and flag 85 set to 3. It waits at the knockdown before sending A. An earlier fixture without the initialized party or confirmation did not reach the map.

[Zweig](../work/tank-scene/play/6b0cc9f5/5b4/trace.tsv) reached DA on frame 1,875. [West Forest](../work/tank-scene/play/6b0cc9f5/5b5/trace.tsv) reached 28 on frame 1,826. Both field command traces and all 17 once-per-second screen samples agree with Japanese v1.1. CPU instruction positions within individual frames vary. Neither script includes a text command and no Japanese labels appeared in these samples. This check excludes the separate Professor encounter 5B3 and the surrounding dialogue. The [checker](../tools/tank_scene.py) retains both fixtures.
