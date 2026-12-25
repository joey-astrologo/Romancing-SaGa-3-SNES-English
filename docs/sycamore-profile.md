# C04 · Right-side numbers on character confirmation

[Paired emulator images](../work/sycamore-profile/aligned/index.html) · [Fixed builder](../tools/sycamore_profile_fixed.py) · [Assembly](../asm/sycamore_profile_fixed.asm) · [Mesen capture](../tests/mesen/sycamore_profile.lua) · [Tests](../tests/test_sycamore_profile_fixed.py)

The private overlay starts from [Portrait](sycamore-portrait.md), `8409b957`. SHA-256 of the test image is `6ff6c7c13f100f0e73a11767c74b0f7b332f6a2758e043b35929919615592c91`. The left side, confirmation question and responses are unchanged. The right panel uses the same ten-pixel pitch as Equipment for both defenses, HP, LP, Tech, Spell, seven attributes and weapon and magic levels. The labels and dividers stay in place. No proportional text spacing choice arose.

## Why there are two trials

The [first approach](../work/sycamore-profile/index.html) copied the native display routine into a different bank and adjusted the formatting calls. Although all eight default heroes and the ABC forest battle checked out, Snes9x reported different starting seeds for 10 of 13 Julian selection sequences. The actor records remained identical. Repeating those 13 inputs on Funds, Ages and Portrait gave exactly the same actor, selections and seed for all three. The [first builder](../tools/sycamore_profile.py) remains for diagnosing this result. Its strict steering check rejects that trial.

The fixed version keeps the native calculations and formatter in place. It adds two transfers during the existing confirmation sequence. Both have constant sizes and no branches on character or selections. One prompt timing loop is shortened for all configurations. The patch does not read or write the random seed, change the sampling routine, or adjust controls.

* The local C5:2A12 wrapper calls 5C:F500. After the existing 1,088-byte question and portrait packet it appends 1,984 bytes for the right panel, filling the primary staging area up to 7E:3727. The same frame queues the seven point references at 7E:3FDE. The next frame uses the original C5:9754 heading path via 5C:FA00 and appends fifteen two-cell rows after the 51-byte question map. The second possible magic row stays blank.
* The two defenses come from 3D42–43. The seven attributes use the game's prepared 4F81–87, followed by five weapon levels from F025–29. New heroes have no colored equipment penalty. The builder checks the eight gear tables against FE:9FA2. It also checks that only one magic school can receive an initial point, so the first magic row is either blank or level 1.
* C5:E8B3 and C5:95F6–96DD establish the starting points. The builder enumerates all 360 hero, star and weapon combinations using the signed modifiers at FE:9649 and FE:9679. HP can be 40 through 195 in steps of five. Tech has 18 attainable values from 0 through 31. LP starts at 10 and Spell at either 0 or 5. These bounds only describe new characters. They do not apply to saved games.
* The guarded new spaces are 5C:3840–3A3F, 3B00–3E27, 3E40–3E46, D000–F44B, F500–F577, FA00–FD0C and FE00–FE62. The delay operand 5C:322C changes from 127 to 119. The chapter's control calculations, E3:F460 formatter and later users in the field are untouched.

## Timing and playback

The longer confirmation uploads finish before the next visible frame. On Julian, brightness is restored on lines 253 and 249 for frames 728 and 729. Both sides already reach line 258 on the preceding frame. The Mesen trace verifies four primary uploads and each brightness change for all twelve routes. The fixed panel's first complete right side appears at 731 for Julian and 761 for Julian with no weapon in these captures. It remains stable through the final screenshot. In the Chestnut combination the Julian screenshots first show the full panel at frame 733 on both sides. The checker identifies the complete right-side pixels at every step, including the optional empty-question frame. It requires the same order, at least 13 consecutive settled images, and at most one frame between paired arrival times.

The timing probe latches the Snes9x beam at C5:9787 in the ordinary prompt loop. This runs only in temporary measurement copies, ending on frame 732. A second probe adds a single NOP before the latch to discriminate nearby phases. The native and overlay measurements agree on both readings, horizontal 64 and 68 at line 237. A nearby loop value of 118 gave 64 and 69. The selected fixed value of 119 matches both native measurements. Gameplay checks use the uninstrumented images.

* The twelve paired Mesen routes include all defaults, the eight-W name, decline, cycling options and Julian choosing no weapon. The independent reconstruction checks all 65,536 bytes in each of 46 VRAM pairs. The screen checks cover 64 image pairs and 26 actor snapshots per route. Actual examples include 31/31 Tech and 5/5 Spell. All eight ordinary Mesen opening seeds remain 4F.
* The [Snes9x steering table](../work/sycamore-profile/aligned/index.html#timing) compares the selected options, 128 actor bytes and the starting seed on 34 routes, including all 13 Julian inputs and three selections per other hero. The typed ABC route agrees through the first forest battle, frame 10,460. These emulator checks sample the possible starts. The 360-case range enumeration is static.

Run `python3 -B -m unittest discover -s tests -p 'test_sycamore_profile*.py'` to recheck the saved evidence. To capture clean pairs in a new directory use

```python
from tools import sycamore_profile_fixed as t
base = t.first.cart()
image = t.apply(base)
root = t.first.ROOT / 'repeat'
t.replay(root, base, image)
print(t.verify(root, base, image))
t.gallery(root, base)
```

The fixed replay, verification and gallery also accept an explicit pair of SHA-256 strings as `parent` and `candidate` for combined builds. The caller verifies the independent layers. Each profile replacement and both recording hashes are checked here.
