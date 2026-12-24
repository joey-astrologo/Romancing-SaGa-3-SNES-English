# Into Loanne after Godwin’s army

[Paired gallery](../work/army-next/evidence/index.html) · [Results](../work/army-next/evidence/results.json) · [Builder and replay](../tools/army_next.py) · [65816 code](../asm/army_next.asm) · [Tests](../tests/test_army_next.py)

The private trial translates Steam line 62031 in event 85C after [Radom’s report](army-radom.md). The earlier optional Sitrep in 85D stays Japanese. Its separate English experiment changes the battle that follows.

| Cartridge | SHA-256 |
|---|---|
| Pine with Radom | `0f394a500f0cc05f84d7519cb62b0659872916cea8d3b611287d93cb335470d5` |
| Loanne victory | `3dbb19bf94d0f71a916c49f449cc878620c3ca61f433ff6c1e75272699c30aa4` |
| Separate 85D experiment | `7c3dff1097748398a29f473bf92352df2c74f6e6fbd8aa5e734bab7f06573400` |

## The Loanne speech

> There's only one man we're after: Baron Godwin. Let's be off!

The local Steam Japanese text matches FC:3244–325B once in the event banks. The lookup for 一 in ただ一人 follows the first Japanese screenshot. The original game shows Godwin’s surname before his title. English calls the same two live character slots in Steam order, FD then 30. The 65816 reader checks the parent event, limit, return address, live name, length and character offset before using the Bold masks.

The first layout put “we're after: Baron Godwin.” on one 142-pixel row. The game wrapped at the end of the row and scrolled the opening line out of sight. The final version keeps “Baron Godwin.” on its own line, with five blank pixels between the words. The first Japanese wait is retained after the period. Advancing scrolls the first line away and adds “Let's be off!” at the bottom. Both frames match the expected lettering at every foreground pixel, including the two retained rows.

| Screen | Japanese wait frames | English wait frames | English foreground pixels |
|---|---|---|---:|
| The target | 50,305–50,554 | 50,306–50,554 | 1,094 |
| Departure | 50,559–50,909 | 50,564–50,909 | 876 |

The original 85C entry and combat stay in place. After the nested call returns with event B4B on map 04B, the speaker at FC:3238 changes from `4B 12` to `4F 5C`. Only bank FC, cursor 3239, end 327D, event B4B and depth zero enter the new speaker. It runs the original 4B handler and operand in the same dispatch. The script from FC:325C through FC:327C, including the call to B49, follows the final speech unchanged. The title and surname open at frames 50,296 and 50,300. The original name buffer retains the title after the last lookup in Japanese and the surname in English.

| Location | Use |
|---|---|
| 53:2C55–2C58 and 53:2D3D–2D40 | Redirect the two previous fallback jumps |
| 53:3400–347F | Speaker, speech and unchanged final commands |
| 53:3800–3999 | Transfer guard, name reader and alignment gap |
| 53:3A00–3BBF | Five masks plus two blank glyph slots for the seven original name draws |
| 54:0680–068F | Sixteen new marker bits |

Before writing, the builder checks the pinned parent, mirrored original bytes at 53:3000–3FFF and zero bitmap bytes at 54:0600–07FF. The regular image leaves the report area untouched. A scan of the native event spans finds only the two intended `4F 5C` callers, Radom and this speaker. The [Mesen fixture](../tests/mesen/army_next.lua) checks 816 dispatches in a disposable probe image. It exercises every bank and 16 nearby mismatches for each of Radom, Loanne and the disabled report. The marker probe checks all 1,286 bank 53 markers across 229,379 reads.

## Controller route and comparison

Each Snes9x 1.63 run starts from a blank save as Khalid. No game state, RNG or inventory writes are needed. The opening uses the same field wait, 7,020–7,319 hold, camp menus, goblin battle and omitted frame 37,469 advance as the Radom trial. The next sequence starts with Down for 40 frames at 39,030, Right for 26 at 39,070 and A at 39,096. It requests the Sitrep, returns to the command menu, starts battle, chooses the default formation, defends and then charges. The exact key durations are in `inputs()`. Both Loanne comparison runs use the same buttons, including the two advances at 50,554 and 50,909.

* All 49,130 field samples per recording agree on event, map, coordinates, activity, RNG cursor and 7E:F000–F4FF digest. Both return to idle in Loanne at 50,997.
* Full 128 KiB work RAM hashes match for 30,137–37,235 and 39,029–50,276 inclusive. These 18,347 frames include both battles through their respective first post-battle speaker commands. All fourteen screenshots outside the two translated frames match exactly.
* These comparisons cover the recorded successful Khalid route. Defeat, Mikhail and other battle strategies remain untested. Some message text inside the battle remains Japanese.

## Why the optional report stays separate

The Japanese source for line 62067 matches FC:3286–32C6 once after dropping one Steam newline and mapping 旗 to the glyph at the start of 旗本. The separate `report=True` image uses the unused 53:3000 region and one additional page stop. It renders the exact Steam wording in two rows followed by four rows, matching 1,139 and 2,746 foreground pixels. It passes through the original 85D opening condition when starting combat.

The two diagnostic recordings add the **same** five-frame A press at 39,525–39,529 to their otherwise identical controllers. At that time the Japanese report is still drawing while English can turn the page. Both exit on the normal 39,918 press. Their memory digests agree through 39,488 and the event, map and RNG cursor samples still agree throughout. A later divergence in 7E:F000–F4FF first appears at 42,604. The [control](../work/army-next/evidence/alternate/attack.png) and [experiment](../work/army-next/evidence/diagnostic/attack.png) show different troop positions at 47,440. The winning outcome alone would miss the problem. The underlying cause remains open. Comparing across the two schedules is also unsafe because that extra input by itself changes the later Japanese battle.

## Recheck locally

Run `python3 -B -m unittest discover -s tests -p test_army_next.py`. Existing recordings can be verified from the project root.

```python
from tools import army_next as a

base = (a.pine_radom.ROOT / "test.sfc").read_bytes()
trial = a.build(base)
report = a.verify(a.ROOT / "evidence", base, trial)
```

To reproduce both pairs in a fresh private directory, use `a.replay(folder, base, trial)` followed by `a.write(folder, base, trial)`. For an explicitly pinned combined variation, copy the original `evidence/control` to `folder/control`, call `a.capture(folder / "trial", image, candidate=digest)` and then `a.verify_pair(folder, candidate=digest)`.
