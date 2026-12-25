# Skills after Equipment

[Compare the menu before and after](../work/hemlock-aliases/categories/index.html) · [Results](../work/hemlock-aliases/categories/results.json) · [Redwood combination](redwood-skills.md)

Opening Equipment and then Skills in the same menu session broke the lower category labels, including the blue Forget command. The problem reproduced on the original third encounter control and after the separate [alias and party number changes](hemlock-aliases.md).

## What overwrites the letters

The party menu loads all 27 [Skills label cells](tech-categories.md) once on entry. C5:F9F9 transfers D7:F600–FCBF to VRAM bytes 6800–6EBF. Equipment needs the same memory. In the paired replay, C5:F4A3 sends 1,280 bytes from 7E:2B28 to 6BE0–70DF on frame 1120. That leaves the first 992 bytes of the category graphics intact and replaces the remaining 736. The marks seen in place of Spear, Bow, Martial, Ward and Forget are the pixels of other menu graphics.

The [repair](../asm/hemlock_categories.asm) requests the full 1,728-byte sheet on entering mode 03 at C5:3D5F. It uses the existing secondary DMA when the queue is empty. The transfer goes through 5D:FC92–FC9E after the existing 3BB0 destination and cost checks, with a dedicated 06C0 size and a final mode guard. It writes the original 6800 address. The branch at 5D:FCC1 leaves costs intact. Other sizes use the size still in A16, replacing the repeated absolute load by a comparison and a branch. The main helper occupies 5D:A200–A27C in a checked expansion mirror. No table, menu choice or equipped skill changes.

## Evidence and limits

The two-member [driver](../tests/mesen/hemlock_categories.lua) loads the same naturally recruited Souffle save on both images. One pair goes through Equipment to Skills, then Spells, the formation screen and the exit. The other opens Skills directly for Katarina and moves the cursor over each of the ten rows. The verifier checks exact Bold ink, including blue Forget, against the original category labels. Every other screenshot pixel must match, except for walking poses verified against other control captures.

Each route checks 2,681 state samples, 46 complete VRAM and party captures, unchanged save bytes and the observed DMA schedule. The sole new transfer runs on frame 1652 after Equipment or 1142 on direct entry. It starts at scanline 229. The display resumes on line 255 instead of 244, still inside vertical blank. All other brightness changes retain the same frame and line. The earlier menu atlas comes back in full. Direct entry leaves the sampled VRAM identical.

A third pair plays Julian's opening with a six-member party. Khalid forgets Artful Slash, then an assisted learned bit allows the test to exercise relearning. Both images match all 1,481 frames of recorded party, cursor, sprite, help and map data and the full event trace. Only frame 13622 changes the unblank line, again from 244 to 255. Two hooks capture different high accumulator bytes in eight-bit mode. C5:43BD reads 0001 and 3B01 while C5:F4F1 reads 0204 and 0604. The following observed calls agree in full. These tests cover the measured paths. An already occupied secondary queue skips the request. Other modes, unexpected queue contention and timing on physical hardware remain unverified.

## Reproduce

The [private builder](../tools/hemlock_categories.py) requires the compact alias cartridge `0fe5f350` and produces `055d9bc0`. Use a new replay directory.

```python
from tools import hemlock_categories as c

base = c.source()
folder = c.ROOT / 'repeat'
c.replay(folder, base, c.apply(base))
c.gallery(folder)
```

Run the archived checks with `python3 -B -m unittest tests.test_hemlock_categories`.
