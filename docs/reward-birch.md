# Additional victory messages

Birch extends the [Willow victory renderer](reward-willow.md) to cover an MP increase, Fish Scale and the singular currency message. The two assisted Katarina fights still produce WP increases, Dragon Scale from Gwayne and 76 aurums from the Abyssal Naga. The additional cases use **display substitutions** after both fights. They show how the messages render. Neither fight demonstrated a new drop or an MP increase.

| Display case | Source and layout | Observed call and return | Screen frame |
| --- | --- | --- | --- |
| [MP Increased!](../work/birch2/rewards/trial/6E6/gain.png) | Steam system 327, 術の力がアップ！, nine cells | 11185–11186 | 11192 |
| [MP Increased!](../work/birch2/rewards/trial/A16/gain.png) | Same solo position on the rooftop | 12412–12413 | 12419 |
| [You receive / Fish Scale!](../work/birch2/rewards/trial/6E6/reward.png) | System 339, item 219, 魚鱗, five cells | 11199–11200 | 11212 |
| [1 aurum gained.](../work/birch2/rewards/trial/A16/reward.png) | System 340, one native digit, eleven cells | 12438–12440 | 12452 |

## How the display changes

The [patch generator](../tools/reward_birch.py) checks the original routines, the Japanese source, all reused graphic strips and the three Willow handlers. It replaces the handlers at their original addresses using the complete prior spans and SHA-256 guards. [The assembly](../asm/reward_birch.asm) adds 517 bytes in previously unused ROM, including 416 bytes of letter tiles.

* C2:CDDE accepts selectors 0 and 1 in the existing nine-cell solo bubble. The M in MP takes the same width as the W in WP, so each half of the line needs two replacement tiles.
* C2:CEE6 accepts the ordinary item panel for item DB or DC. Both the archive and the remaster strings map DB to Fish Scale. Its second line starts 15 pixels farther right to reuse the last five tiles of Dragon Scale. Both lines fit the same window. Other items and inventory-full messages retain their old paths.
* C2:CF4B leaves the decimal formatter and its number tiles in place. The new suffix runs only when the digit count and first digit both equal one. The first 32 pixels of the existing suffix are shared. The [Willow amount fixture](../tests/mesen/reward_amounts.lua) also passed display checks on the standalone patch and combined Birch cartridge for 2, 10, [11](../work/birch2/plural/trial/11/reward.png), 101, 1111 and [11111](../work/birch2/plural/trial/11111/reward.png). Every case kept the plural and its original call and return frames.

## Mesen checks

The [display fixture](../tests/mesen/reward_birch.lua) takes checkpoints on the Willow cartridge at 11177 and 12404. It reloads the same state for each side. At C2:CDC2 it selects MP and restores the original WP selector after C2:CDE2. For Gwayne it temporarily selects item DB at C2:CE7A, checks that the game resolves the Japanese item at FD:0958, and restores DC at C2:CEEA. For the rooftop it substitutes the single digit 1 at C2:CF11. Neither test grants the displayed reward.

The verifier compares all staging bytes, including the borders and native digit, and checks the frame outside each changed area. It requires all 360 MP pixels, 268 and 269 item message pixels, 344 singular suffix pixels, and the ordinary panel outlines. Cartridge digests, the selector, item ID, amount, position and both draw timestamps must match.

The ordinary [Birch boss replay](../tests/mesen/birch-boss.lua) uses no message substitutions. The rooftop WP window was partially drawn in some Mesen screenshots at 12419, even with identical award buffers and draw frames. A fixed capture at 12423 shows the complete bubble. Its frame is recorded separately and checked by `reward_willow.verify(..., birch=True)`. This changes the screenshot schedule only. Gwayne's shorter WP display and the original Willow rechecks keep their earlier cues.

## Reproduce the additional display checks

Run `python3 -B -m unittest discover -s tests -p test_reward_birch.py` to check composition, source guards, actual decoded tile pixels, and detection of damage to adjacent tiles. The following standalone check creates fresh checkpoints and paired Mesen captures in a new directory.

```python
from tools import regression as r, reward_birch, reward_willow, willow_build

parent = willow_build.build()
image = reward_birch.apply(parent[1])
root = r.WORK / "reward-birch-recheck"
print(reward_birch.replay(root, parent, image))
print(reward_birch.verify(root, parent[1], image))
print(reward_willow.amounts(root/"plural", parent, image,
                            root/"checkpoints/menusA16/start.mss",
                            amounts=reward_birch.PLURALS))
```
