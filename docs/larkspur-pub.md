# Loanne pub patrons and bartender

[Paired Snes9x pictures](../work/larkspur-pub/6508997b/index.html) show a private overlay on Flax 644a4cda. Five scripts cover 14 English Steam records. The gallery separates the assisted Julian branch. The checkpoints come from the ordinary Ellen and Sarah walks, plus Ellen after recruiting Khalid. Replaying recruitment for 7,721 samples and entering the pub for 433 samples gives identical states on both cartridges.

| SFC event | Steam lines | Checks |
| --- | --- | --- |
| 497 | 50781 | Archfiend Palace and Pidona from place slots 37 and 00 |
| 498 | 50794, 50807, 50810, 50817, 50820, 50822 | Lance and Matriarch Mausoleum from 0E and 3C. Julian's longer reply uses the original test on F482. |
| 499 | 50829, 50842 | Ellen hears recruitment advice. Sarah gets the additional warning. The earlier AD8 redirect remains in place. |
| 49A | 50851, 50854, 50856, 50858 | Greeting, all three cursor positions, B, Banter, and both outcomes of Part with ally |
| 49B | 50873 | News unlocks Myules. Steam describes the port and the original Japanese mentions a ship. Keep the Steam wording for editorial review. |

## Timing and spacing

The two assistance cases change only one byte each before the first sample. The Julian branch uses F482 = C1 with Ellen still visible. Discovery clears the already-set Myules bit in F475. The original and trial restore it on tick 234,723. To keep that timing the original 35 16 82 runs before the final three draw blocks of the longer Steam clue. Text completes three ticks later. All input, exit, party, inventory and clock comparisons match except a single added A press at 225,173–175 for Steam's pause in 50810. The 2B 08 hold in the last response takes 18 samples on each cartridge. It begins nine ticks later because of the longer first sentence. The last sentence finishes 11 ticks later. Both versions return control at 225,723.

The menu and ordinary short replies use native single-dispatch skips to preserve the original readiness ticks. The initial menu wait begins at 234,610. Two fixed place substitutions per 497 or 498 invocation remove ten temporary WRAM call-depth samples per visit. Their immutable names and IDs are checked against the original place slots and the local Steam tables. No party name is substituted.

For polish, the longest wide line is 198 px and the longest narrow line 127 px. The latter leaves 17 px before the right edge. Keep the 50810 break after “You know!” and start “Go see for yourself.” on the last row after the native timed hold. The first version ran these two sentences together. The selection colors are checked separately from ordinary Bold. In nine of the 34 compared pictures two animated lamps differ. The exact lamp rectangles match an independent control recording three frames earlier. All pixels outside the confirmed lamps and dialogue fields must match at the same tick.

## Reproduction

The overlay digest is 6508997b4f2f576f8905f87aa0a26b91d7f6bdd58bbb598a9df5ae32a5433cb8. The five original scripts remain at FB:34A9–35C7. Slot redirects point to 75:AF50–B352, including terminal lookahead bytes. The incremental bitmap at 71:B2FA–B37A adds 185 marks. Mesen checks 3,072 selectors and 74,184 bank probes. Eleven pairs cover 6,587 samples per cartridge.

Run the following in Python with a new output directory and the existing Taftan, Cumin and Savory checkpoint recordings available. If the local post-recruitment state is absent, first run u.approach(u.ROOT, c.b.read()) in a clean scratch directory.

```python
from tools import larkspur_pub_check as c, larkspur_pub_run as u
root = u.ROOT/'repeat'
u.replay(root)
c.probes(root, record=True)
print(c.verify(root))
with (root/'index.html').open('x') as report:
    report.write(c.gallery(root))
```

For a combined cartridge, call u.record(folder, cart) and c.joined(folder, cart, digest). The verifier requires every original overlay byte, trace sample and screenshot to match the standalone trial. Run python3 -B -m unittest discover -s tests -p test_larkspur_pub.py to recheck the reference.
