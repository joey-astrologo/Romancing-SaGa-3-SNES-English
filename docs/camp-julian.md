# Julian at camp · Steam event 854

[Full field screenshots](../work/camp-julian/index.html) · [Replay data](../work/camp-julian/59fd49e1/results.json) · [Compiler and checks](../tools/camp_julian.py) · [Tests](../tests/test_camp_julian.py)

This 8 MiB experiment continues the [three earlier branch restorations](camp-literal.md) from image `2e415463…`. The output is `59fd49e1a5f7987d7db692d19048808793158ea3a767d58966552090f8b5b237`. All four English speeches now use the Steam words, punctuation and pauses. The last two rows include the entire moving reply “C'mon! We've not a moment to lose!” The stock action still begins after the speech.

## Live name and source difference

Line 61311 uses the original live Monika call. Her name starts at x = 97 on the third row. The masks blend the start of “from” into the final name block. Both word gaps in “Monika from harm?” measure five pixels in the field. This uses one stop.

The Japanese response at 61327 includes a Julian name lookup. The Steam English cells leave it out. The new branch therefore omits `4A 00` there and keeps all three Steam sections, including “You've already brought me here in one piece.” No Julian player name is inserted. His displayed name in other scripts is unaffected by this change.

The default route sees Monika as an NPC. Two supplemental tests supply a three-character and an eight-character Japanese name for that lookup. The latter starts with the original three bytes. Both edits get an extra stop before “from harm?” on a separate row. The next row begins at x = 97 with a five-pixel gap between those words. There is no horizontal gap to the preceding name on that path.

## Evidence

- The **controller-only** Julian route in Snes9x matched 21,497 consecutive earlier field samples through frame 26996. The interpreter entered 854 at 26997. All seven dialogue frames match the expected ink, including retained rows after scrolling. The six input waits ended at 27060, 27090, 27150, 27180, 27210 and 27240.
- The return to the calling event at 44:6A83 came at 27264, 62 frames later than the prior branch. The next map transition took one fewer frame. The script became idle at 27596, 61 frames later. The field image at frame 27800 differed only in a moving sprite near the top. With the same elapsed time after idle, the image at 27861 matched the prior 27800 frame byte for byte.
- The two **assisted field** tests change the active character and eight player-name bytes for frame 27026, then restore them before 27027. Both verify the temporary bytes, both original-map name screens and the idle destination at 27627. The extra stop is reached only in these tests.
- Three **assisted Mesen** runs use the [Spruce fixture](../tests/mesen/camp_spruce.lua) in Katarina’s room. The first question is partly below the screen in that room. The verifier compares all 20 full tile buffers, plus 87 earlier buffers against the [expanded Rowan controls](../work/rowan4/expanded/julian854/). All runs follow the 852 → 853 → 854 route, restore the saved return and reach B35 and B3A. Mesen reaches 91 of 95 markers on each path. Four suffix markers are unique to each variant.

## Storage and regression

The event uses 528 bytes at 42:4C00–4E0F, a [105-byte guard](../asm/camp_julian.asm) at 45:1100 and 192 mask bytes at 45:1200. An earlier version hooked the general name dispatch. It moved the B41 cursor by a frame in Julian’s forest fight at 25045. The final guard only intercepts the bank-42 fallback at 45:1060. The earlier checks and all pre-camp timing now match.

Run `python3 -B -m unittest tests.test_camp_julian` for the offline checks. To recheck the saved captures, run the following in Python. Use `c.capture(root, parent, image)` first in a fresh folder to repeat the emulator runs.

```python
from tools import camp_julian as c, camp_literal, juniper_checks, rowan_build, regression as r

parent = camp_literal.build(juniper_checks.english(rowan_build.build(), mp=True)[0])
image = c.build(parent)
root = r.WORK / "camp-julian" / "59fd49e1"
print(c.verify(root, r.WORK / "rowan4/expanded/julian854", image))
page = c.gallery(root)
```
