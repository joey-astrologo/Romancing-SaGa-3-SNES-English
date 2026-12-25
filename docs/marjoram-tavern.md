# Khalid’s memory in event 847

[Controller gallery and closing pace comparison](../work/marjoram-tavern/index.html) · [Compiler and replay](../tools/marjoram_tavern.py) · [Regression tests](../tests/test_marjoram_tavern.py)

These are standalone, private trials based on Fennel `e7474956`. They leave the release files, shared character dictionary and source tracker alone. The translated event starts in the Sinon tavern, moves outdoors for the memory and transfers to 84A. Steam calls this sequence `opend0`. The original shared selector chooses 847 for Khalid. There is no choice prompt inside it.

## Source accounting

The Japanese Rev 1 event spans FC:1564–1835. The direct directory in Fennel instead selects 42:69A2–6CED. That copy has six English entries, 59399, 59412, 59425, 59430, 59437 and 59526. Twelve additional rows have unique automatic candidates. The study accounts for ten more through complete ordered alignment, bringing the event to 28 Steam entries. The trial supplies **22 new translations**. Every original speech instruction is accounted for. Of the 27 uninterrupted runs, one contains both 59502 and 59512. Every new English page must match the local Steam text after whitespace reflow and expansion of the three places and Khalid's default name.

| Steam | SFC evidence for the additional ten |
|---|---|
| 59313 | The innkeeper answers at FC:15B9. Initial へへ uses two 9E glyphs. The database also uses that glyph for ヘ. |
| 59339 | The second half at FC:163C begins with `3B 24`, Naj Desert. 暮 is 23AB. |
| 59386 | FC:169C is the second timed call after 59384, before the window closes. |
| 59405 | The complete window at FC:16BF ends with 姫. The longer near-match at FC:16B5 belongs to 59399, which has the extra ～. |
| 59420 | FC:16D7 is the single め following the separate timed ひ～. Steam splits the English into “Seriously.” and “Unless...” in this order. |
| 59445 | FC:1711 contains only `4A 04`. The native default name appears in the lower window. Steam adds the exclamation mark. |
| 59476 | The speaker resumes at FC:175D. Steam inserts a leading line break and another before El Noor. The Japanese text matches with those two edits reversed. |
| 59488 | FC:1786 begins after a speaker change. Remove one leading Steam break, match `3B 4E` and `3B 03` to Akbar Pass and Ryblov, and use 2296 for 越. |
| 59502 | FC:1798 follows another speaker change. Remove the leading Steam break. 誉 is 23C5. |
| 59512 | FC:17C1 continues in the same window. Restore the commented-out first break and put one newline before the pause. 優 is 22E6. |

Independent Japanese fragments confirm all five local character readings. The verifier finds each fragment exactly once in Rev 1.

| Glyph | Steam line | Start of surrounding match |
|---|---|---|
| へ | 14738 | FB:FD7E |
| 暮 | 65624 | FB:68BB |
| 越 | 29059 | FA:3B35 |
| 誉 | 61746 | FC:2ECB |
| 優 | 57745 | FB:CB3F |

## Pages and pacing

The renderer uses the existing Bold font. The two successive calls in 59384/59386 and 59418/59420 each need two lines. The stock one-line preset automatically clears when it fills its last block, hiding the text. A native two-line bubble keeps both calls visible as the character moves. Each still appears at its own timed cue. The scene uses 39 distinct captures for its 28 records, checking 62 new or retained lines against the font pixel by pixel.

The manual variant B follows all 27 Steam pauses. Steam combines the two pauses on 59332, adds a pause each in 59460, 59488 and 59502, then gives Fatima four manual pauses in the last three records. Four additional controller holds of 120 ticks each keep the corresponding text visible until confirmed. In this slower test 84A starts at 3,997. On the ordinary test the four presses land on 3,240, 3,270, 3,300 and 3,330. B extends the silent beat before Fatima speaks from the SFC’s 34 ticks to 90. The final fade begins only after confirmation.

Automatic A follows the cartridge’s timed closing. It keeps the same English words and uses 23 manual pauses. Four independent cold screenshots delimit the last sentence. At 3,335 the lettering is incomplete, at 3,336 and 3,357 all of “Call me Fatima!” is visible, and at 3,358 the screen is black. The span of 22 ticks is about 0.37 seconds at 60 frames per second. This is too quick for a comfortable first reading. B is recommended.

## Controller and timing evidence

The default fast replay uses Snes9x from reset. A release holds Khalid’s answer about the desert to the Japanese exit. Fifteen A taps rejoin 59526 during the outdoor exchange. Only ticks 1,228–1,347 and 2,580–3,125 of this controller tape are overridden. Both the prior and new scripts reach 84A on tick 3,518. Fennel and B agree on every event ID, map, position, party hash, clock and sampled random cursor across 27,700 observations from tick 900 through 28,599. All nine later pictures, including the forest, combat and camp, match exactly. The comparison distinguishes an obsolete return pointer left by the Ryblov command through 3,780. Whole memory hashes differ. The test makes no claim of identical scratch buffers.

Without the input adjustments the first cutaway loads 120 ticks earlier. Even though 84A begins on the original tick, the next loading sequence can diverge at 7,144. The adjusted tape restores this timing for B. The initial A trial reaches the same 84A transfer but fails the long comparison at 7,144. All nine later screenshot comparisons alone would miss that divergence. The long check remains strict.

The short replays enter I, Luna and WWWWWWWW through the keyboard. Each name and its punctuation must match the expected pixel mask. The original three location commands read their own buffers in all of these runs. The default route also invokes `4A 04`. The edited branch uses the existing variable-width player-name path. The ROM’s original Japanese event data and the earlier six-entry English copy remain untouched.

## Isolated allocation and reproduction

The compiler checks the event directory, original windows, stock bytes, three place slots, player-name slot, name reader, mirror data and candidate long-address references. The candidates in the reserved text span are pinned byte patterns within data at file offsets 2A745A and 3C5221, their copies, and 5ABEC2. No claim is made about every possible indirect reference.

The event slot at 41:2963 selects 53:D700. B ends at 53:DE7F exclusive. The first-depth name fallback at 67:A3A9 redirects to 67:D500. The copied Fennel reader checks 847 and its return range, then uses four records and 21 mask slots. Its own miss resumes the former target. Only 67:A508 supplies the extended marker limit. The isolated bitmap begins at 67:A740 with a zero-filled gap for other scenes and ends at 67:AB60 exclusive. A joined compiler must preserve the earlier scenes’ markers and dispatch chain.

From the project root with the private inputs available, generate the comparison in a fresh folder and run its checks.

```sh
python3 -B - <<'PY'
from tools import marjoram_tavern as m
root=m.ROOT/'repeat'
base=m.f.read()
image=m.apply(base)
m.replay(root,base,image)
print(m.verify(root,base,image))
print(m.gallery(root))
PY
python3 -B -m unittest discover -s tests -p test_marjoram_tavern.py
```

The A comparison image can be built with `m.apply(base,manual=False)`. For the longer controller campaign pass `m.presses(image)` as zero-based overrides on top of the existing tape. The eight-character keyboard version needs the same offsets relative to its confirmation. All outputs go under the private working folder.
