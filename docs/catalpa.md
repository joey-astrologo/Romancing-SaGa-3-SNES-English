# Catalpa · private 8 MiB trial

[Before and after](../work/catalpa/funds/index.html) · [Script coverage](../work/story-map/catalpa/index.html) · [Emulator results](../work/catalpa/funds/results.json) · [Private ROM](../work/catalpa-hardware/RS3-Catalpa-ExHiROM.sfc)

The expanded file has SHA-256 `6edc5603762ded8f6e05515d44b843149715203646dc9dc5bbb6d701604daa02`. Keep a separate save. Physical testing so far covers the aligned Rowan prototype. The standard files remain the [Juniper preview](preview-juniper.md).

## At Loanne Palace

The controller route continues through [Ellen and Sarah](throne-sisters.md), [Katarina](throne-katarina.md), the reward and the time card. The next conversation remains Japanese in this build. The two new exchanges add 11 distinct Steam records. The script tracker lists 268 across 67 scripts. The eight sampled openings reach 70 scripts and 29 of these contain tracked English. A script can contain both languages.

The recording covers 6,684 boss frames and 24,851 field frames. The two pauses start one and two frames later than in the preceding scene study. Both accept the planned presses at 74,000 and 74,200. The four earlier automatic timers still hold for 180, 164, 112 and 76 frames.

Seven characters each have six assisted edits. The checkpoint test changes the player and name together. During the walk, the upper bubble can move one tile. Each top and bottom border is compared with a control containing the same edit. Every panel must match the expected lettering and five-pixel title gaps. Eight W’s for Ellen or Sarah leave the smallest input margin at 17 frames. The six full camp keyboard runs check another 238 frames and 64 joins.

## Party Funds

The [wallet](sycamore-digits.md) uses 10-pixel digit spacing. Fifteen amounts and changes cover 0 through 10,000, including 10,000 back to zero. All 90 snapshots retain the original party state. Seven exit frames show a different previously recorded torch phase. All eight forest outcomes match. The new checks account for the wallet tiles during the move to Skills and Spells, including their inactive copies. A control that expects the old wallet still fails on the first changed Skills frame.

The save tests compare each compact balance with the earlier digit shapes. For bsnes they also check the neighboring blended pixels and reject changes outside the digit strokes. Twelve boots, nine writes, 27 reloads, 171 save panels and six name imports passed. The 3,072 event lookups and 473,605 marker probes include 265 royal audience markers.

All eight battle item replays and 116 spell cases passed. There were 57 casts. The 42 spell names here cover Thomas’s first position. Later position and [alignment studies](../work/magnolia_slots/review.html) remain separate. The approved cutoff is an absolute difference of at least ten pixels between margins.

## Reproduction

Run from the project root with the private inputs and earlier recording directories available. Use a new directory for a full capture.

```sh
python3 -B -m tools.catalpa --capture work/catalpa/new
python3 -B -m tools.catalpa --recheck work/catalpa/funds --stage
python3 -B -m unittest discover -s tests -p 'test_catalpa.py'
```

The [builder](../tools/catalpa.py) applies both chapter layers and the wallet in both orders. Staging checks the fresh image against the recorded digest and refuses to replace conflicting files.
