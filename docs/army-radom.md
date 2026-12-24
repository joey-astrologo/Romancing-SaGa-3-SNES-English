# Radom reports after the goblin battle

[Paired screens and review note](../work/army-radom/evidence/index.html) · [Replay data](../work/army-radom/evidence/results.json) · [Builder](../tools/army_radom.py) · [Name and transfer code](../asm/army_radom.asm) · [Tests](../tests/test_army_radom.py)

This private trial follows Khalid through [the first army menu](army-orders.md), wins the goblin battle and shows all three speeches on the original camp map. The settled input is `e68889666faeffcca034b1de8b74282d8cab3f2321a32c5ced9f91bc4e7d2088`. The result is `ee662836a59028facabbc5df5148b09f67a0f752ab294393d4760637fd8f862d`.

## Review the meaning of 61940

The original Japanese has Radom say he should have gone straight to Mikhail’s side. He says his own decision to join his father-in-law Godwin’s camp merits death. Steam gives him these words.

> Normally, my father-in-law should be standing at your side, but Godwin's betrayal has surely earned him the death penalty.

The trial keeps the English source, including the change in responsibility. Steam omits the explicit Mikhail reference at FC:3110. Godwin’s name still uses a live lookup, with the apostrophe and adjacent letters in the same proportional font. No spelling or wording changes were made. The separate source review remains open.

| Steam line | Original span, exclusive end | Japanese waits | English waits | English rows |
|---|---|---:|---:|---:|
| 61940 | FC:3109–3159 | 2 | 1 | 4 |
| 61960 | FC:315A–31AA | 2 | 2 | 3, then 2 |
| 61974 | FC:31AB–31D3 | 1 | 1 | 3 |

Re-encoding the three Japanese cells yields one match each in the event banks. For 61940, the only unmapped glyph is 義 in 義父. The local match uses 22 75 there, based on the visible second Japanese page. All four English screens matched the full foreground masks, including the earlier rows retained by each independently scrolling window.

## Why only the speech moved

Moving the entire event shifted the army simulation. The first observed difference in the digest of 7E:F000–F4FF appeared at frame 32,448. The [command frame](../work/army-radom/trial/command.png) and [later troop positions](../work/army-radom/trial/result.png) differed from [the control](../work/army-radom/parent/result.png). The initial experiment returned to the same idle frame. That alone would have missed the change.

The checked build leaves event 85B in its original directory and preserves all its bytes through the battle and return to map 24E. The nested battle check sets the event ID to B40. Its return resumes the 85B script. Only at FC:3106 does the trial replace the original speaker instruction `4B 01` with `4F 5C`. The guard checks bank FC, selector position 3107, end 31D8, event B40 and depth zero. It moves the cursor to 53:2800, sets the new limit and executes the original 4B handler with its original operand in the same dispatch. The final story flag and local map jump are unchanged.

* The English suffix occupies 53:2800–2A6B. Its 125 markers lie within 54:0500–054C.
* The reader and transfer code occupy 53:2C00–2D40 including alignment padding. Five masks occupy 53:2E00–2F3F. The old 53 name reader still takes both original Sinon limits. Its unrecognized-limit branch at 54:2112 now reaches the jump at 54:2180 after both comparisons miss.
* The existing bank 53 path for 4F 5C is unchanged. Its fallback at 54:2247 checks the new location. The [Mesen probe](../tests/mesen/army_radom.lua) entered all 256 bank cases plus 16 wrong locations, limits, events or depths. Only the exact match reached the speaker handler. Bank 53 entered Sinon. The other 270 cases resumed the original no-op. An independent 229,379-dispatch probe matched all 1,270 bank 53 markers, adjacent banks and excluded modes.

## Gameplay evidence

Both Snes9x routes started at power-on with blank saves. Khalid selected the default formation and ordered an all-out attack. The accepted replays use no checkpoint, event redirect or game-state edit. The exploratory route search used temporary checkpoints. The final 36,524 field samples per version agree on the event, map, position, activity, party and inventory digest, and RNG cursor. The full 128 KiB of work RAM had the same digest on each of 7,099 frames from entry at 30,137 through the first speaker instruction at 37,235. The command and troop frames match byte for byte.

The English route skips one button pulse during Radom’s first speech because Steam contains one fewer pause. The four remaining advances finish on the same frames in both versions. The guard resumes the translated speaker at 37,236. The Godwin lookup starts at 37,262, consumes five name bytes and resumes at 53:286F. Both versions return to idle on map 262 at 38,448. Other battle strategies, defeat and Mikhail’s route are outside these results.

## Recheck

Run `python3 -B -m unittest discover -s tests -p 'test_army*.py'`. With the private recordings and local cartridge fixtures, recheck as follows.

```python
from tools import army_radom as a, tavern_84c_join as j
base = a.orders.build(j.images()[1])
trial = a.build(base)
report = a.verify(a.ROOT / "evidence", base, trial)
```

Use `a.replay(folder, base, trial)` in an empty folder for fresh recordings and then `a.write(folder, base, trial)`. For an explicitly pinned combined cartridge, use `a.capture(folder / "trial", image, candidate=digest)` and `a.verify_pair(folder, candidate=digest)` with the original settled control under `folder / "control"`.
