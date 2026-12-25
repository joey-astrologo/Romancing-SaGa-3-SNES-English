# The shared pub conversations

[View the paired screenshots](../work/parsley-pub/paired/index.html). The controller routes start with Katarina at power-on. One takes her to the Myules counter alone. The other recruits Tatyana and asks to part with her. Both runs use the gate trial as the control.

## Steam matches

| Event | Native source | Steam | Verified action |
| --- | --- | --- | --- |
| B30 | FC:C69E | 16101 | “There's nobody here.” when traveling alone |
| B33 | FC:C705 | 16152 | Five variations on the protagonist’s question |
| B34 | FC:C710 | 16172 | “I make out all right.” |

The [builder](../tools/parsley_pub.py) checks both languages against the local database. The Japanese question uses the local encoding 23 EB for 景 and calls BE0 to supply its speaker-specific ending before the final question mark. The male protagonists get だ, Monika gets ですか, and Sarah, Ellen and Katarina get no extra characters. Steam already includes the question punctuation in 16152. Its additional record 16169 has empty English text.

English B33 reads the original protagonist flag A9. For Sarah, Ellen and Katarina it retains the silent BE0 call. The other two variations supply the complete Steam sentence directly. The original BE0 script and its separate use in 057 remain intact. All text uses the same Bold font. The longest banter row is 99 pixels, the bartender's reply is 105 and the solo line is 111.

## Cartridge changes

| Event | Start | Exclusive limit |
| --- | --- | --- |
| B30 | 53:5498 | 53:54D0 |
| B33 | 53:5228 | 53:535C |
| B34 | 53:5158 | 53:517D |

Each limit has a zero lookahead byte. B30 retains its first 16 bytes, including the party check and speaker setup, and uses two timing skips before the existing 43. B34 uses one skip. The overlay adds just three directory entries and 73 glyph starts. No shared rendering routine changes. The guards check the prior directory entries, the Japanese source and expanded mirrors, adjacent ownership, blank marker ranges and long references. Four existing patterns plus their mirrors occur in repeated data, a map record and a message. Their surrounding bytes must match the original. Indirect reads elsewhere cannot all be ruled out by this scan.

Static checks locate the paired B30 and B2D calls in 15 native scripts, and paired B33 and B34 calls in 10. The relocated Myules caller retains its original handoff. The two controller tests exercise 4CD and 4CF in Myules. Other taverns can use different speaker positions and have no visual coverage here.

## Replay evidence

The control SHA-256 is `6b9f4364be87c5a7fe85e4754cfb9752a275320850550ec27f302d6b88019575`. The trial is `27986117bddc977f338097fe28d7ace76ab969fb1a30c048e727ceaebd2c2eb5`.

* The first 21,240-frame control replay matches the complete earlier Parsley pub trace. The overlay first changes the script cursor at tick 20,559. B30 reaches its wait at 20,574 and dismisses at 20,720 in both cases. During banter BE0 starts two ticks later and B34 starts one tick later. The different command counts compensate by the wait at 20,987. The same A input closes it at 21,159. Only the two intended pictures change.
* The second 23,400-frame route gets Souffle as Tatyana’s alias. At 22,900 the two-member party enters B30. It returns at 22,904 without drawing the solo line. B2D, B2E, B31, 4D0 and B32 follow with matching timing. The member list and Tatyana’s refusal remain in Japanese. All nine screenshots match, including the return to the pub at 23,400. The party retains both characters, alias and character bytes 25 12, and 2,100 aurums.
* Each cartridge supplies its own checkpoint from tick 19,924. One pair presses B for banter. Another temporarily clears A7 to check the shared 8B9 reply, which remains unchanged. Eight assisted pairs change only the low nibble of F4BE at 20,070 and restore Katarina’s ID at 20,280. Katarina’s sprite remains in view throughout these speaker checks.
* The [verifier](../tools/parsley_pub_check.py) compares every measured input, map, position, active state, name, randomizer and F000–F4FF digest. Cursor, stack depth, intermediate event IDs and full memory digests can differ during the text changes. The 12 paired routes cover 49,300 ticks and 52 pictures per cartridge. Every translated block executes and the full foreground pixel sets match the expected lettering. Separate Mesen probes check all 3,072 event lookups and 229,379 dispatch samples.

| Assisted speaker flag | Original wait | English wait | Extra drawing ticks |
| --- | ---: | ---: | ---: |
| 0–3, male protagonists | 20,107 | 20,118 | 11 |
| 4, Sarah | 20,107 | 20,127 | 20 |
| 5, Ellen | 20,107 | 20,122 | 15 |
| 6, Katarina | 20,107 | 20,107 | 0 |
| 7, Monika | 20,110 | 20,110 | 0 |

The same input dismisses every assisted exchange at 20,324. A separate set of 12 assisted replay pairs checks single-frame A pulses around both waits on Sarah’s longest branch. With one-based controller frame numbers, the first accepted frame moves from 20,109 to 20,129. Each is two frame numbers after the zero-based field wait tick. Pulses during the extra drawing time leave the full question and answer on screen. Neither version buffers them. Every accepted pulse dismisses the window nine ticks later. Party, RNG, position and name samples match even when only Japanese has dismissed. These 12 additional comparisons are counted separately from the gallery runs.

## Reproduction

Run `python3 -B -m unittest tests.test_parsley_pub`. To repeat with the existing independent gate probes and Parsley controller control, use a new folder.

```python
from tools import parsley_pub as p, parsley_pub_check as c

base = p.parent()
trial = p.build(base)
folder = p.ROOT / "repeat"
c.record(folder, base, trial)
result = c.verify(folder, base, trial)
c.gallery(folder)
c.record_edges(folder, base, trial)
c.verify_edges(folder, base, trial)
```
