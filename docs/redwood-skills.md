# Redwood Skills comparison

[Equipment followed by Skills and direct entry](../work/redwood/skills/index.html) · [Timing and data](../work/redwood/skills/results.json) · [Cause and repair](hemlock-categories.md)

The private Redwood image `dfb1523e` contains recruitment, the dessert names in menus, compact party HP and LP, the ferry and Kick. It still loses five category labels when the player views Equipment before Skills. The [joined helper](../tools/redwood_skills.py) checks the source digest, reconstructs the independent repair against the compact stage and applies it only where both parents agree. The result is `b031393c258ea2cd2a80f922b34591a573779425ce42137ab391d415e4cb62d5`.

| Route | Result |
|---|---|
| Souffle after Equipment | All ten labels restored. Frame 1652 adds a 1,728-byte transfer. The other 784 recorded transfers retain their frame, destination, source and size. |
| Katarina straight to Skills | All ten choices display correctly at each cursor position. All 46 VRAM snapshots agree. Frame 1142 adds the refresh alongside the original 1,174 transfers. |
| Khalid in the six-person party | The event trace and 8,583,876 bytes of live menu and party evidence agree through forgetting and assisted relearning. The extra transfer occurs on frame 13622. |

Both two-member replays boot from the same naturally recruited Souffle save, preserve it and compare 2,681 state samples each. All three pairs have one unblank write on scanline 255 instead of 244, during vertical blank. The same two temporary high accumulator differences described in the standalone report occur on the six-member route. These are Mesen checks. Busy secondary queues and physical hardware remain untested.

Use `python3 -B -m unittest tests.test_redwood_skills` to recheck the archived comparison. Reproduce with a new folder as follows.

```python
from tools import redwood_skills as s

root = s.ROOT / 'repeat'
s.record(root)
print(s.gallery(root))
```
