# Compact victory amounts

Aspen addresses the B01 and B02 number review. The rooftop victory now displays [76 aurums gained.](../work/aspen3/rewards/trial/76/reward.png) using the existing Bold dialogue digits. [Birch showed the same payment](../work/aspen3/rewards/control/76/reward.png) with the original 14-pixel advance. Bold uses a seven-pixel advance for all ten digits, including 1. There is one clear column between neighboring digit strokes and four between the last digit and the English suffix. The original window dimensions remain unchanged.

The amount shown in the normal assisted Abyssal Naga victory is 76. The other twelve cases below use the same victory and substitute digits **after** the game credits the wallet. These screen tests do not establish that any enemy pays the substituted amounts.

| Digits | Checked examples | Draw → return | Capture |
| ---: | --- | --- | ---: |
| 1 | [1 aurum](../work/aspen3/rewards/trial/1/reward.png), [8](../work/aspen3/rewards/trial/8/reward.png) | 12438 → 12440 | 12452 |
| 2 | [76](../work/aspen3/rewards/trial/76/reward.png), [10](../work/aspen3/rewards/trial/10/reward.png), [11](../work/aspen3/rewards/trial/11/reward.png) | 12439 → 12441 | 12453 |
| 3 | [101](../work/aspen3/rewards/trial/101/reward.png), [888](../work/aspen3/rewards/trial/888/reward.png) | 12439 → 12441 | 12453 |
| 4 | [1111](../work/aspen3/rewards/trial/1111/reward.png), [8888](../work/aspen3/rewards/trial/8888/reward.png) | 12439 → 12441 | 12453 |
| 5 | [11111](../work/aspen3/rewards/trial/11111/reward.png), [12345](../work/aspen3/rewards/trial/12345/reward.png), [58888](../work/aspen3/rewards/trial/58888/reward.png), [60987](../work/aspen3/rewards/trial/60987/reward.png) | 12440 → 12442 | 12454 |

## Cartridge behavior

The [assembly](../asm/reward_aspen.asm) reuses the ordinary currency call at C2:CF4B. The original decimal formatter still runs and supplies the digit count and values in work RAM. The displayed number is redrawn with Bold only for the standard payment string, at the expected position and width for one through five digits. The larger wallet-full message, prices, other menus and combat damage displays use separate routines.

The renderer runs eight complete temporary Japanese glyphs from the first ten source bytes, then restores the mode and byte count. This leaves time for drawing the English digits on the same frames as [Birch](reward-birch.md). The renderer clears the inner tiles up to the measured right border. It then walks the digits from units to the left, shifting the outline and ink planes of each successive glyph one additional pixel into its neighbor. The resulting seven-pixel spacing uses the existing masks at ED:DB00. The small lookup table accounts for the alphabet ordering of 0, 2 and 1. The suffix starts on the next tile. Only the single digit 1 selects the singular patch.

The two prior handlers are replaced under SHA-256 guards. Two helpers at FF:F761 and FD:6174 and a lookup table at FF:F7E1 occupy 213 additional ROM bytes. Eight temporary bytes on the CPU stack hold the digit position, index, row count and mask. The direct page and stack pointer are restored before the suffix transfer.

## Battle table boundary

An early build placed the digit helper at FE:39AD, where a long run of FF bytes begins. C2:A89B scans a list at FE:394B in two-byte steps and checks for FF at C2:A89F. The first FF at FE:39AD ends that list after 49 records. Placing the helper there made the loop read 69 extra pairs before reaching the next FF. On Julian’s Snes9x route the Garuda battle returned to the field at 25183 instead of 24944. The wallet remained at 100 through this transition. Relocating the helper and its index table keeps the original list terminator intact.

## Checks

The [Mesen fixture](../tests/mesen/reward_aspen.lua) starts at frame 12404. The wallet goes from 100 to 176 before the formatter at 12432. The display-only substitutions retain that payment and leave the bank at zero through 12466. The ordinary 76 case writes no digit overrides. The [verifier](../tools/reward_aspen.py) compares both cartridges' registers and balances, checks the digit array before and after drawing, verifies all 1,024 bytes in the panel buffer and compares each digit, suffix and outline pixel. Every pixel outside the payment area must match. The call and return frames above matched the Birch captures.

Run `python3 -B -m unittest discover -s tests -p test_reward_aspen.py` for patch guards, border and grammar checks, and all 100 digit pairs at each of the four possible neighboring positions. For a new standalone emulator run, choose an unused output folder.

```python
from tools import birch_build, regression as r, reward_aspen

parent = birch_build.build()
image = reward_aspen.apply(parent[1])
root = r.WORK / "aspen-amount-recheck"
print(reward_aspen.replay(root, parent, image))
print(reward_aspen.verify(root, parent[1], image))
```
