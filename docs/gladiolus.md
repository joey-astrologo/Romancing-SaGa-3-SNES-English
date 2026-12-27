# Gladiolus · Battle notices and dialogue

[Comparison](../work/gladiolus/index.html) · [Checks and hashes](../work/gladiolus/verified.json) · [Tests](../work/gladiolus/tests.log)

The seven [system notices](../tools/battle_open.py) use Steam system 282, 283, 296–298, 356 and formation skill 65. The assisted fixtures vary the initiative flag, forbid escape or select the original notification pointer. The tests compare the tile writes, screenshot lettering and party bytes. Cannot Flee! finishes drawing one frame earlier. Both versions return to the same command handler at 10578 and restore the list at 10588. A separate ordinary Defend replay matched 2,800 sampled states.

The [battle script reader](../asm/battle_lines.asm) handles the defeat header and slots 33–45 hex. Slot 32 keeps the previous Evil Ogre routine. [The encoder](../tools/battle_lines.py) matches Steam final_battle 2–20 in SFC order. It keeps the explicit pauses and spreads the English lettering across the original letter ticks. Live action and opponent references first go through C2:0943. The compiled name table covers 1,154 source pointers. Defeat uses the current party leader name above Steam system 299. Muse’s two replies also use the separate C2:CA85 balloon path.

The [event fixture](../tests/mesen/battle_lines.lua) redirects the victory handler in a temporary image. It exercises all 20 scripts, two additional typed names, 13 selected window headers and both party balloons. The 37 pairs match on entry and return frames, stack depth and sampled random cursor. The test compares each rendered line against the Bold font. The representative fight supplies Gwayne and Pollen. Actual event triggers, final battle scenery and all possible dynamic operands remain for the later route pass. The fixture changes are absent from both staged files.

Run `python3 -B -m unittest tests.test_battle_lines` to check the replay evidence and `python3 -B -m tools.gladiolus` to recheck the private pair against Honeysuckle and Japanese v1.1.
