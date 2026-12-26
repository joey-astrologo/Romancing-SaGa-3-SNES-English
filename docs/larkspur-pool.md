# A fourth field script pool

[Three Help comparisons](../work/larkspur-pool/verified/index.html) · [Reader and storage guards](../tools/larkspur_pool.py) · [Checks](../tools/larkspur_pool_check.py)

This is an independent Daisy study. It adds **zero translation records**. Three existing English government Help messages test the entire path through the selector, script fetch, glyph marker, text renderer and ordinary menu exits. The untouched parent is `c475dc0ad06d1f08d85099e15059750603faaf1afb5494704c7ea77b1799556e`. The empty reader is `378c1769021f0b72e5cfe387c1d5d01f612bf06c59c2aa6d07e19d0400f901d1`.

## Placement

Daisy still matches the original ROM mirror throughout banks 72 and 73. The scanner excludes possible long calls, jumps, loads, stores and compares in either Daisy or the original, including eight surrounding bytes, then aligns usable script areas to whole marker bytes. This leaves 84 spans totaling 62,080 bytes. The current reservation for the two cave scripts is 73:4068–4C3F and 73:7F48–8BCF, inclusive. Their capacities are 3,032 and 3,208 bytes including the required terminators. The static scan cannot establish the absence of every possible indirect read.

| Script range | 2,048-byte bitmap, inclusive |
| --- | --- |
| 73:0000–3FFF | 72:0D80–157F |
| 73:4000–7FFF | 72:3CE0–44DF |
| 73:8000–BFFF | 72:CAD0–D2CF |
| 73:C000–FFFF | 72:E7A0–EF9F |

An attempted even bank 76 failed on the isolated CPU probe. The existing BIT #01 at 41:5841 rejects even banks before entering the expanded reader. The trial uses 73 and leaves that earlier code intact.

A single BNE displacement at 74:6EA3 changes from 2A to 3C. Only a bank mismatch in the Cosmos reader takes that branch. The new 70 bytes at 74:6EE0–6F25 check 73, require depth below 16, subtract one from the cursor with 16-bit wrap and index one of four slices. Both rejected paths use the original Cosmos exits. A hit uses the established name-aware compositor at 6B:0B24. The ordinary 75 reader retains its path for hits, misses and depth rejection.

## Guarded comparisons

Mesen covers all 3,072 selector entries and 147,912 reader calls on each cartridge. This includes both ends of every quarter, depth 0/15/16/256 across all 256 banks, the EF exceptions and a complete consumed-byte sweep of both 75 and 73. The 6,002 existing marks in 75 stay in place. A synthetic all-ones test produces 65,536 hits at ordinary depth, including the wrap from cursor zero. This artificial bitmap only tests the CPU path.

All Daisy selector banks retain their timing to within a single 40-master-clock refresh crossing, including a comparison at every position in 75. The new comparison costs 38 extra master clocks on unused odd bank misses 57 through ED outside 75. The old E1 path reaches it only on a forwarded 6000–7FFF miss. Daisy's actual selectors use 42, 43, 44, 4D, 4F, 53, 55, 75, EF, FA, FB and FC. The installation guard rejects a parent that assigns any script to the new comparison.

The Snes9x comparisons use the same 821 bytes and 165 glyph marks for 951–953. The first two placements cross a slice boundary. The last tests the uppermost slice. Each set has 14 controls, 27,720 frames, 84 screenshots and both A and B advances. Two assisted rating conditions and the money and castle fixtures are retained from the existing Help tests. The empty trial also requires full WRAM hashes to match at every frame. On a relocated script, the checks account for the moved PC and limit, compare the game-state fields and party block and independently match every screenshot byte, each wait interval and the expected Bold pixels. These checks do not change spacing or wording.

| Trial | Moved payload start | SHA-256 prefix |
| --- | --- | --- |
| Empty | Original 55:EA90 | 378c1769 |
| All bits set, CPU only | Original 55:EA90 | d92734ec |
| First boundary | 73:3D00 | a7386ef0 |
| Second boundary | 73:7F80 | 6e0301aa |
| Upper slice | 73:C300 | ef86d251 |

## Repeat

Run `python3 -B -m unittest discover -s tests -p test_larkspur_pool.py`. For fresh captures use an unused folder.

```python
from tools import larkspur_pool_check as c
root=c.p.ROOT/'repeat'
c.run.record(root)
c.run.record(root,screens=True)
print(c.verify(root))
with (root/'index.html').open('x') as out:
    out.write(c.gallery(root))
```

For later scripts use `larkspur_pool.build(daisy.read())` once and add the split marker writes from `map_edits(parent,first,end,marks)`. Here end excludes the trailing NUL. Check the final bitmap with `validate(cart,marks)`. The isolated reader validator checks the changed instruction and new code first, then runs the earlier immutable verifier against a copy with just that displacement restored. All earlier modules remain unchanged.
