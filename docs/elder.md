# Elder · The Professor and the Moses gates

[80 paired views](../work/elder/index.html) · [Checks](../work/elder/verified.json) · [Regression tests](../work/elder/tests.log) · [Overall progress](../work/cumin/progress.html#pace)

## Dialogue and timing

The Professor’s introduction, dance, pet returns, Algernon, dragon machine and secret room now use Steam dialogue. Both Moses gate events call the same pass request. Mesen checked all eight protagonist versions, alternating between the two entrances.

There are 113 source IDs across 11 scripts. Mullein already used 81971 and 82273 in two otherwise Japanese scenes. Elder keeps those lines and adds 111 records across nine previously untranslated scripts and two partial scripts. Of the 111 additions, 63 are fragments of the dance. The eight repeated words and syllables at the climax each follow their original staging cues. Count the full performance as one passage when assessing writing volume.

The compiler pairs each Japanese fragment with its Steam counterpart and composes nine English lines. It schedules each cue at the nearest interior 16-pixel block boundary and preserves the order of cues that share a boundary. The independent check removes glyph blocks and line feeds from the cartridge and compares every remaining performance command with Japanese v1.1. Both assisted runs reached the final wait at frame 3,611, against 3,601 in Mullein. The ten-frame difference is about a sixth of a second.

The first trial lost two replies after the performance because the original waits came before line feeds. Both now have manual pauses. The first rat exchange retains Steam’s “anyway” for the editing pass. See [wording](editorial.md) and [layout](spacing-review.md).

## Verification scope

All 27 paired Mesen cases have matching quest bytes at the exit or handoff. The samples include four menu selections, 97 English screens and 128,969 checked text pixels. The fixture supplies flags, party size and protagonist at Julian’s opening. It enters the mansion dispatcher for the first meeting, a greeting, a new job and Mikhail’s encouragement. The introduction and the performance run separately up to each scene handoff. Verify their natural transition, music synchronization, actor placement and the chase during the full playthrough.

The build reserves six formerly empty events 7A6–7AB. The introduction to the dragon machine uses the existing 4F reader. The remaining new data uses the existing 4D reader and its bank 51 glyph table. The two older translated bodies in 42 and 44 stay intact. Their guarded selectors now point to complete scripts.

Use `python3 -B -m tools.elder` to reproduce the build and `python3 -B -m unittest tests.test_professor` to run the focused checks.
