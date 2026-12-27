# Harebell · the Minstrel’s tales

[44 comparisons](../work/harebell/index.html) · [Checks and hashes](../work/harebell/verified.json) · [Regression tests](../work/harebell/tests.log)

Harebell builds on Elder. The separate Zweig tournament experiment is excluded. The 11 scripts from 8C1 to 8CB now use all 35 corresponding Steam records. Their Japanese text is checked against the original event bytes. The stories include Ferdinand, Forneus, Buné and Dora, the relics, and all five new verses. The English list keeps the remaster’s names. The five new verses still follow the original selection flag.

## Reading and play

A full-screen story window has 15 columns and 12 rows. English leaves the last column open, centers each line and uses blank rows between stanzas. The Forneus and dragon stories each retain five manual pages per section. Ferdinand has four manual pages with the original delay before each of the first three pauses. The Minstrel asks about the second half of Dora’s story over two pages. Both answers and the branch that skips the question preserve the original flag behavior.

The live name in the Vanguard, Aunus, Buné and Alloces verses uses the first party member. The original delays remain. Each of these four verses now waits for a button and closes before recruitment, like the Loanne verse. The [first English trial](../work/minstrel/4148c3d7/recent/page2.png) appended recruitment on the same line as the live name. The final [verse](../work/minstrel/b5664111/recent/page2.png) and [invitation](../work/minstrel/b5664111/recent/page3.png) use separate windows.

The 15 paired Mesen cases enter events in the opening room. Two enter the existing Minstrel menu and continue through recruitment. The others enter individual tales or their selectors. The 60 English screens include the three distinct name cases Julian, Luna and eight W’s. The selected row in the old-song menu differs by one shade in the pulse. Two dark background pixels under the subsequent invitation differ in the recent-song test. The text and recruitment flags agree. Natural encounters and reading pace remain for Phase 7.

## Field reader

The [reader](../tools/story_space.py) extends the bank 73 mismatch at 74:6EE3. It leaves the earlier successful paths intact. Each new region checks depth, subtracts one from the consumed cursor with word wrap, checks the bounds and reads the corresponding marker. Old code handles the actual character and name rendering. These are half-open intervals.

| Script region | Marker start | Before | After |
|---|---|---:|---:|
| 61:0000–5800 | 4C:4D40 | 21,480 | 19,360 |
| 67:0000–4400 | 4C:B380 | 16,136 | 14,744 |
| 6D:0000–3D40 | 4C:D3B0 | 14,968 | 13,792 |
| 71:C000–10000 | 72:A810 | 15,488 | 14,656 |
| 7D:0000–5900 | 4C:66A0 | 21,640 | 19,016 |

These regions match the original mirrors on Elder. Existing allocations include the Help atlas before 4C:30C0, the four bank 73 marker slices, the bank 67 palace reader at 4400 and its higher tables, the battle graphics starting at 6D:3D40 and the existing army graphics below 71:C000. The scan excludes nearby potential long operands, partial marker bytes, short fragments, existing selectors and reserved data. It cannot establish the absence of every computed read. The existing Help atlas and all 145 paging entries still match.

The [Mesen checks](../tools/story_space_check.py) compare the real reader with Elder on a synthetic marker pattern and again on Harebell. Each sweep has 242,696 calls including all 256 banks at depth boundaries, the previous 73 and 75 sweeps and every byte in each new interval. The playable build has 1,498 marked blocks in the five regions. The selector fixture checks all 3,072 lookups. A separate [allocation test](../work/harebell/allocation.log) wrote one temporary sample per region and read back all nine samples and markers. The total remaining capacity is 97,760 bytes in separate runs. None of the fixture code is included in the playable build. Run `python3 -B -m unittest tests.test_minstrel` to verify the saved captures and recompute the image.
