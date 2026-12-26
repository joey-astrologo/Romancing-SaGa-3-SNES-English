# Travel plans at the Loanne pub

[Compare all five controller paths](../work/larkspur-cross/b16d0f45/index.html). The control is Carnation 4acd8f5f and the independent overlay is b16d0f458f52d733600f6b504e702916caefb2179cdb248a48344b9a3251b269. The control already includes [Thomas and Sarah](larkspur-table.md).

| Scene | Steam lines | Walk after resuming | Control returns |
| --- | --- | --- | ---: |
| 465 → 46A, Khalid talks to Thomas | 49018, 49036, 49051, 49059 | From 76,994, Down 65, Left 67, Up 22, Right 16 | 78,362 |
| 46E → 473, Thomas talks to Khalid | 49407, 49422, 49430, 49449, 49463, 49471 | From 115,530, Up 69, Right 19, Up 34 | 117,330 |
| 477 → 47F, Thomas declines the invitation | 49775, 49787, 49794, 49798, 49805 | From 115,530, Up 40, Left 13, wait 3. Down and A, also B then Down and A | 116,232 |
| 477 → 47F → 480, Thomas invites Ellen and Sarah | Same opening through 49798, then 49812, 49822, 49830, 49834 | Same walk. Confirm the first row | 116,582 |

The 19 local Steam entries include two empty English continuations (49430 and 49798) and one pause (49830). The other 16 supply wording. The player-name substitution is live. The original fixed name slots for Ludwig and “Want to come?” resolve to Steam 80 and FA in hexadecimal. In 473 the Japanese game inserts んだ via B8B after the first few words of Thomas’s answer. The remaster folds this into 49422. The verifier checks the original six ticks in FC:D9CD–D9DE starting at 115,985. The Japanese last-dispatched ID then remains B8B while the English last ID stays 473. Both dismiss the other traveler at the same tick.

Steam gives Thomas two pages and Khalid three for their middle exchange. The Japanese source splits those five as three and two. The same controller advances all ten pages. Review the speaker change at 116,430 and the line break after “in” at 116,110 during final polish. The longest line “soon. Would you care to” advances 126 pixels in eight blocks. All pages use the existing Bold spacing and fit even with eight Ws. In 47F the original short delay command repeats eight and ten times to preserve the first wait at 115,618 and the choice from 115,932 through 116,067. B leaves the menu open. Acceptance adds Ellen and Sarah in slots two and three.

The Snes9x recordings resume the two Cumin checkpoints. Five pairs use the original controls with default Khalid or the keyboard name Luna for Thomas. The other 16 pairs vary only eight initial player-name bytes. All 30,826 samples per side match for buttons, party state, position, RNG, clock and funds. All 140 English panels match expected Bold pixels, retained replies and selection colors. The last field images differ by 45, 58 or 62 light pixels, checked against previously recorded lamp phases in the pub. No change to the native script, common renderer or choice handler is required.

The overlay uses 75:5870–5A56, 75:5D78–5FA4 and 75:60C0–63BF inclusive. Mesen verifies 3,072 selectors and 74,184 bitmap paths. All 333 new marks appear during gameplay. Run `python3 -B -m unittest discover -s tests -p test_larkspur_cross.py` with the local evidence present. To repeat in a new directory use the following.

```python
from tools import larkspur_cross_check as c
root = c.s.ROOT/'repeat'
base = c.b.read()
c.u.paired(root,base,c.s.build(base))
c.probes(root,record=True)
print(c.verify(root))
with (root/'index.html').open('x') as report:
    report.write(c.gallery(root))
```

For combined images use `c.u.record(folder,cart)` then `c.joined(folder,cart,digest)`. Both accept `only_natural=True` to run only the five original checkpoint routes. Each included full trace and every screenshot must match the standalone trial.
