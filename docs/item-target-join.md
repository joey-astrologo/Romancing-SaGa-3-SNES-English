# Inventory recipient panel with compact party figures

[Side-by-side Mesen captures](../work/item-target-join/index.html) · [Verifier](../tools/item_target_join.py) · [Right-panel design](item-target.md)

Ash `5b6124b1` shows compact party numbers at left and the English recipient panel at right. The comparison uses `73cbb573`, produced by removing only the seven recipient patches and recomputing the header checksums. It agrees with the independent Ash build with targeting disabled. Both images retain the left-side party code, names and number tables.

The four paired Mesen boots cover Skill Salts, a Twig of Life, changing the selected character and a Barrier Stone used on two people. Each starts with an assisted inventory. The second character in the last two scenarios is a temporary Julian record with 999 HP and room for 100 MP. No recovery values are injected during use.

| Check | Result |
| --- | --- |
| State and item timing | 10,564 matching frame samples |
| Actor, flag and bag data | 316 identical 1,280-byte snapshots |
| Recipient panel | 36 screen comparisons and 80 refresh calls |
| Left party numbers | 36 rendered rows checked with their map, color and tile bytes |
| Changing recipient | 13 consecutive tile snapshots, second recipient complete at 9434 |
| Group recovery | 187 consecutive video memory checks, frames 9490–9676 |

The left-side checks inspect both images at frames 8100, 9600 and 10110. The 512 × 448 screenshot must show the exact compact HP and LP figures from the game values. The verifier also checks where the map places the numbers and whether the name row leaves their reserved cells blank. On the right the existing label, point, background and warning-color checks run unchanged. As in the [isolated comparison](item-target.md), active recovery screenshots can show slightly different stages of the animation. For group use, each English dynamic upload is compared with the control’s native counters in video memory. No update lag was observed there.

Both Ash images agree on menu entry, the cancel and confirm actions, the party change, the item count, random cursor and the walk after closing the menu. Relative to the older isolated Pine comparison, both two-member runs show one earlier field-menu sample at frame 7891. The values at 7E:57B7 and 7E:3D7F are 28 and 01 hex at that point. Pine had FF and 08 until frame 7892. The joined test checks this one sample explicitly and pins the rest of the original timeline. This is an emulator result for the scripted inputs and assisted records.

## Recheck

Run `python3 -B -m unittest tests.test_item_target_join tests.test_item_target` to check the joined and original scenarios. For a new compatible image, use an empty folder and pass the expected digest. The replay uses at most two Mesen workers. For existing captures, omit the replay line.

```python
from tools import item_target_join as target

image = target.CART.read_bytes()
root = target.r.WORK / "item-target-join-new"
target.replay(root, image, candidate=target.SHA)
print(target.verify(root, image, candidate=target.SHA))
print(target.gallery(root, image, candidate=target.SHA))
```
