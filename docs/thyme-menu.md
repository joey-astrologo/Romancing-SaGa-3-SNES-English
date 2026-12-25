# Signed Equipment changes

[Compare the two sign positions](../work/thyme-menu/paired/signs.html) · [Before and A](../work/thyme-menu/paired/option-A.html) · [Before and B](../work/thyme-menu/paired/option-B.html) · [A measurements](../work/thyme-menu/paired/checks-A.json) · [B measurements](../work/thyme-menu/paired/checks-B.json)

Both private trials use the same ten-pixel pitch as [Saffron’s Equipment totals](saffron-menu.md) for the changes in physical and magic defense. The comparison uses Mesen captures from a 512-pixel-wide screen. The color, sign shape, alignment of the digit columns, suppressed leading zero and native blue plus on zero stay intact. Only the sign position differs between the two options.

| Version | Gap before one digit | Gap before two digits | SHA-256 |
| --- | --- | --- | --- |
| Basil control | Original digits | Original digits | `7207fcf81dca9d0ee08c0ca7975b14c381a9eb5ea42168809e8474e30194d890` |
| A keeps the sign in place | 6–8 px | 12–14 px | `0c2ff622076c25477a5e0aaca10f2e05e0d5053b54fc7fb14247de542baa2256` |
| B moves the sign four pixels right | 2–4 px | 8–10 px | `c31ac2777f206e524f6bb811ec12781e9fda6e37a751f64493566bb73bba6a35` |

The gaps above are measured on the eight pictured examples. B reduces the space before two digits and leaves at least two clear pixels for every value from 0 to 99. Moving the sign further would crowd single digits. The tens and units shift five pixels right and one left respectively, with the same extra pixel of centering for 7 used elsewhere.

## Implementation

The [overlay](../tools/thyme_menu.py) checks the existing Equipment code and graphics before changing either image. A redirects just the two five-byte sites C5:68F4 and C5:6918 to Saffron's existing 65:D0A0. That routine still invokes the native formatter C5:CBA8 and then adjusts the completed tile references. C5:D818 still writes the signs in the proper palette. Neither version changes armor, inventory or the arithmetic that calculates the difference.

B also selects two shifted sign masks at the original two sign calls. The source remains the native plus and minus at ED:BFC0. The two extra 64-byte cells fit in the existing 65:D000–DCBF reservation. The loader checks the original mirror for the additional storage. B uses the prior [packet layout](../asm/chestnut_equipment.asm) with the [Saffron shield case](../asm/saffron_menu.asm) pointed at its new cache location. The upload at 65:D780–DCBF and restoration at 65:D200–D73F now cover 1,344 bytes each. The temporary queue in 7E:372C–3C6B is immediately followed by the backup of the four original map packets and terminator in 7E:3C6C–3C98. B adds 128 bytes per Equipment graphics transfer. Both options restore the full original display on exit.

## Display and input evidence

The [primary recorder](../tests/mesen/thyme_menu.lua) uses the same boot and controller path on both sides. The Japanese names match local Steam Japanese data, and the archive and Unity spellings agree on the six English armor names. The verifier checks the actual SFC physical and magic stats at FE:0180 plus nine bytes per armor ID starting at 96. It derives each expected change from those stats.

| Case | Setup | Expected result |
| --- | --- | --- |
| Normal | Katarina from power-on, no inventory writes | Leather Armor over Silk Shirt shows +6/+1. Remove shows −3/−3 and returns the shirt to the bag. |
| Mixed | Supply Shucho Armor and Byakko Armor | +10/−10, then −15/−25 on removal |
| Swap | Supply Star Mail and keep it selected | +29/+21, then equip Star Mail and return Silk Shirt to the bag |
| Neutral | Supply Koryu Armor and Byakko Armor | +0/−10, then −25/−25 on removal |
| Limits | Supply wide display arguments only | +99/+10 and −99/−10, then cancel. Calculations remain +6/+1 and −3/−3. |
| Last | Supply four shields | Exit from Wondrous Bangle’s lone 99% display and verify restoration |
| Shoulder | Supply five extra party members and their normal starting equipment | Eight shoulder-button switches, including both directions and wraparound |

The [additional recorder](../tests/mesen/thyme_menu_extra.lua) observes all reads in the reserved region during shield and shoulder runs. Each of the 12 observed copies per option read the expected consecutive source bytes through 65:D041. The supplies exercise the menu directly. They do not establish natural acquisition of that gear or party.

For each standalone option all 11,347 game-state observations and 462 complete party and inventory snapshots matched the control. Across all 22,388 trace rows, calls and results matched on the same frames after accounting for the expected return address, relocated sign pointers and transfer sizes. The 18 signed calls and every settled defense value matched the original. The largest sampled timing difference was 3,364 master clocks within a frame. All 22 transfers finished in vertical blank. Entering and switching finished on scanline 253. Exiting finished on 239–241 for A and 240–242 for B. The wider transfer in B can take one more scanline at exit. No active display frame or input changed on these paths.

Each option passed 1,231 full VRAM comparisons, including every frame around the first appearance, sign change and removal of the update. The verifier predicts both tile rows and checks each moved ink pixel against the native mask. For 104 whole screenshots it restores the blank background from an earlier screen and draws the expected masks in native blue or red. All matched at the original sample time in the standalone runs. A replay can use a neighboring control screenshot for animation only where one was recorded. Its exact offset is reported, and VRAM and state always use the original frame. This study only covers Mesen and the listed routes.

## Reproduction

Use a fresh working directory and the private Basil control, local item database, Japanese Rev 1 and Mesen. This records the control once and proves both options.

```python
from tools import thyme_menu as t
control = t.base()
root = t.ROOT / 'repeat'
t.replay_choices(root, control)
t.compare(root, control)
for closer in (False, True):
    image = t.apply(control, closer=closer)
    t.gallery(root, control, image, closer=closer)
```

For a combined cartridge, use a control containing all other changes. Call `t.replay(root, control, image, closer=True)` for B or omit the keyword for A. Use the same arguments with `t.verify` for a read-only recheck or `t.gallery` to verify and write the report. The verifier requires the complete candidate to match the exact overlay on the supplied control. The [tests](../tests/test_thyme_menu.py) cover both SHA values, original-data guards, arithmetic, the full two-digit range and the local recordings.

```sh
python3 -B -m unittest discover -s tests -p 'test_thyme_menu.py'
```

## Combined Thyme A

The [combined gallery](../work/thyme/trial/equipment/index.html) and [full measurements](../work/thyme/trial/equipment/checks.json) compare the combined image `403d830cbf73b759334cdc7f696316fbf5ad5436ed015463e89898baccd23586` with its no-menu control `4b3cba1f65e388605c5ee8c9be7b7fb5a9fc9880ffe70fcf80d7eb2261b6158b`. All seven pairs passed. Each side's entire trace and blanking log matches its corresponding standalone recording byte for byte.

Three PNGs needed an [independent phase recording](../tests/mesen/thyme_menu_phase.lua) for a moving sprite or cursor. The verifier compares the full trace and blanking log to the original on each side, plus inventory and VRAM at the target tick. It then compares all 65,536 VRAM bytes, 544 sprite bytes and 512 palette bytes for 13 consecutive frames around each target. All 39 frame pairs agreed after applying just the predicted signed tile changes on the active picker. No sprite area is masked.

* At tick 8880 after normal removal, the original trial matches the repeat control at exactly 8880. Both original frames match each other at 8879 and 8882.
* At tick 8640 on neutral and wide values, the gallery uses the two original images at 8638, the last common cursor pose before the target. The neutral trial at exactly 8640 matches the repeat control at 8640 with the signed change applied. The wide trial at exactly 8640 matches the independent Basil control at 8637 with the same transformation. This additional control must have the expected Basil digest and the same full controller trace, blanking log, party sample and VRAM at 8640 as the combined control.

The [Formation verifier](../tools/sequoia_formations.py) accepts Thyme A through an explicit option. Eight recorded Formation cases matched 22,888 states. The two Skills routes matched 5,362 states and 92 VRAM samples, including the [English heading on entry](../work/thyme/trial/formation/skills/equipment/after/2940.png) and [on return](../work/thyme/trial/formation/skills/equipment/after/3120.png). Equipment still made exactly two extra transfers. The opt-in checks the combined digest, original sign layout and both signed number calls. Earlier Saffron and Basil guards remain active.

```python
from tools import thyme as t, sequoia_formations as f
root = t.FINAL
image = t.read()
control = (root / 'no_menu.sfc').read_bytes()
equipment = t.menu.verify(root / 'equipment', control, image, closer=t.CLOSER)
formations = f.verify(root / 'formation', image, compact=True, thyme=True)
```

For fresh recordings use `t.menu.replay` first, followed by `t.menu.record_phase(root / 'equipment', control, image, mode)` for each of `normal`, `neutral` and `limits`, then `f.capture(root / 'formation', image)`. The phase checks are only used if same-run screenshots require them. The exact screenshot phase can vary between captures.

## Aligned Thyme A

The [aligned gallery](../work/thyme/aligned/equipment/index.html) and [measurements](../work/thyme/aligned/equipment/checks.json) use `e0aae4a2dfa3778fe54106355993be1b7f7309f137f3603bec54ee16553b3610` against `d13aaca7076efe6a062ff4df1dfec09818070ab0760f4797891a4c385afe0fad`. The seven paired runs again matched all 11,347 state observations, 462 party samples, 1,231 complete VRAM samples and 104 scheduled screenshots. The full controller traces and blanking logs on each side were byte-identical to the standalone A proof. No signed preview needed a separate recording.

After leaving Equipment, moving characters required repeat captures at tick 8880 for both normal and shoulder routes. The shoulder proof also checks the return to the party list at 9000. **All 39 repeat frames** in these three 13-frame windows matched on the same ticks in full RGB screenshots, VRAM, sprite RAM and palette RAM. The verifier checks the original pictures as well. Both 8880 candidates match the independent repeat controls at the same tick. The original six-person control matches the standalone Basil control at 8880. At 9000 the six-person candidate matches the Basil control, and the original combined control matches the repeat candidate at 8999. The additional reference must reproduce the exact original trace, blanking, party and VRAM data. No part of the animated portraits is excluded.

The [Formation heading](../work/thyme/aligned/formation/skills/equipment/after/2940.png) and [return](../work/thyme/aligned/formation/skills/equipment/after/3120.png) remain English. All eight Formation routes and both Skills routes passed. They use a separate SRAM-based driver under `formation/skills`. The Formation opt-in accepts only the two named Thyme A digests and verifies the sign hooks and combined image hash.

```python
from tools import thyme as t, sequoia_formations as f
root = t.ALIGNED
image = t.read(root)
control = (root / 'no_menu.sfc').read_bytes()
equipment = t.menu.verify(root / 'equipment', control, image)
formations = f.verify(root / 'formation', image, compact=True, thyme=True)
```

The fresh-recording procedure is the same as above, using `t.ALIGNED` and the `normal` and `shoulder` phase routes. The [tests](../tests/test_thyme_menu.py) retain both sets of measurements and reject each no-menu input as a Formation candidate.
