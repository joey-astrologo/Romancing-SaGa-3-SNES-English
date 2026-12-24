# Party victory messages

Spruce draws **HP Increased!**, **WP Increased!** and **MP Increased!** at the character who earned the gain. The [fixture](../tests/mesen/gain_spruce.lua) resumes Julian’s party before the forest battle at frame 9800. Desert Lance keeps the starting formation. The other standard cases change only the formation at 7E:F322. All use the same A inputs for four frames every thirty frames. The game chooses the attacks, damage, growth candidates and awards.

| Formation | Character and gain | Linden | Spruce |
| --- | --- | --- | --- |
| Desert Lance | Thomas WP 11 → 12 | [13121](../work/spruce3/party/control/10/13121.png) | [13121](../work/spruce3/party/trial/10/13121.png) |
| Wedge | Sarah HP 70 → 71 | [12984](../work/spruce3/party/control/1/12984.png) | [12984](../work/spruce3/party/trial/1/12984.png) |
| Whirlwind | Ellen WP 10 → 11 | [12239](../work/spruce3/party/control/2/12239.png) | [12239](../work/spruce3/party/trial/2/12239.png) |
| Whirlwind | Thomas HP 75 → 84 | [12286](../work/spruce3/party/control/2/12286.png) | [12286](../work/spruce3/party/trial/2/12286.png) |
| Rising Phoenix | Sarah HP 70 → 71 | [13237](../work/spruce3/party/control/3/13237.png) | [13237](../work/spruce3/party/trial/3/13237.png) |
| Genbu Stance | Ellen HP 85 → 92 | [13257](../work/spruce3/party/control/4/13257.png) | [13257](../work/spruce3/party/trial/4/13257.png) |
| Assisted Whirlwind | Ellen MP 0 → 1 | [12239](../work/spruce3/party/control/mp/12239.png) | [12239](../work/spruce3/party/trial/mp/12239.png) |
| Assisted Whirlwind | Thomas HP 75 → 84 | [12286](../work/spruce3/party/control/mp/12286.png) | [12286](../work/spruce3/party/trial/mp/12286.png) |

## Why the second gain matters

The assisted Whirlwind case changes Ellen’s Soryu level to 1, WP maximum to 250, MP maximum to 0 and battle usage to Soryu at frame 11864. Both opponents have already fallen. The game calculates the MP gain and rolls for the other characters. No reward selectors, random values or growth results are injected.

An early version took longer drawing MP. Although the call and return both stayed on frame 12232, the random table index at Thomas’s HP check was one entry behind. At C2:DC7C on frame 12240 the result changed from $1B at index $01C8 to $41 at $01C7. Thomas lost the 9 HP gain. The [renderer](../asm/gain_spruce.asm) now limits the temporary Japanese suffix to four characters for WP and three for MP before replacing its tiles. This allows time to copy the two extra tiles per row for the M. The helper restores the original draw mode and count. In this replay, [Linden’s rolls](../work/spruce3/party/control/mp/rng.tsv) and [Spruce’s rolls](../work/spruce3/party/trial/mp/rng.tsv) match, including the later HP gain.

## Coverage and limits

The existing display calls at C2:CD9E and C2:CDDE stay in place. Their handlers at FD:A88C and D8:DB70 share the native D7:E5E3 coordinate lookup and the existing Bold HP, WP and MP tiles. The only additional cartridge space is 61 bytes at E3:6880. The previous FF byte stays intact. The tested party windows start at screen positions (80,135), (128,151) and (136,55). HP uses 76 pixels of a 104-pixel strip. WP and MP use 77 of 120. Tile alignment shifts the label a few pixels relative to the rounded border. The letters retain the same spacing across positions.

The [verifier](../tools/gain_spruce.py) compares both ROM hashes, attack and award frames, random draws, party positions, battle records, and 1,130 bytes of field data after each fight. Each screenshot is taken seven frames after the text draw returns. Checks cover the full 16 KiB staging capture, 64 KiB video memory, 544 sprite bytes, every pixel of the English label and every pixel outside its strip. These cases cover three actors and the listed stat increases. Other formations, characters and party skill level messages need further testing. [Solo skill checks](gain-linden.md) remain separate.

Run `python3 -B -m unittest discover -s tests -p test_gain_spruce.py` for the source, storage, lettering and two-actor regression checks. To repeat the paired fights on the standalone change, use a fresh directory.

```python
from tools import gain_spruce, linden_build, regression as r

parent = linden_build.build()
image = gain_spruce.apply(parent[1])
root = r.WORK / "spruce-party-recheck"
print(gain_spruce.replay(root, parent, image))
print(gain_spruce.verify(root, parent[1], image))
```
