# Lunaria · companions and trials

[Gallery and all 116 records](../work/lunaria/index.html) · [Readback and traces](../work/lunaria/verified.json) · [Pace](../work/cumin/progress.html#pace)

This private build adds 46 scripts and 51 selectable rows. It covers invitations and refusals, the hair question in 41D, Julian’s request, Flurry’s blade, Boston’s replies, directions for the trial of royalty, the tomb of Al-Awadh, Lance and the approach to Huang. The 13-page account of the Abyss Gates keeps a separate stop for each of the four locations.

## Storage and control flow

Feverfew had 2,392 bytes of free dialogue space in bank 73. Lunaria uses the existing 4F reader without changing its code. The allocator checks the survey’s free ranges and verifies the original bytes, selectors and empty marker bytes before writing. The new scripts contain 13,463 bytes plus alignment and separators. The survey finds 29,048 bytes still available in 4F.

Boston’s Japanese helper supplies two different sentence beginnings for a shared ending. Both English records include the ending. Event 0BC now uses the helper’s condition inline, with a measured displacement over the first complete answer. The old 0BD helper remains intact. In 0CE, the original condition skips the two kana for “again”. The first English trial jumped into a glyph, leaving stray Japanese and losing the beginning of the sentence. The final branches select distinct complete records 28903 and 28908. The verifier checks conditional skips as well as explicit relative jumps. Tests decode both paths on each side of each branch and reject a damaged displacement.

Flurry’s three requests use the fixed item selected by 40 00 1B. The compiler checks its source slot and English name. The two palace prompts use the live leader name through the existing variable-width compositor. The longest supported spelling fits before the comma and the following words. Trial acceptance in 97A inherits a small window. The first trial broke “Mausoleum” in half. The repaired version fits all three pages. The letter in A03 keeps the address and the signature on their own lines and the three original pauses.

## Evidence and limits

39 paired Mesen samples check 29 menu choices, the quest bytes and the script destinations. 118 English screenshots cover 92 records and 174,292 foreground pixels. The fixture uses Julian’s map with controlled initial states, including Katarina, Ellen and edited names. The ring exchange stops at command 43 after the flag write. That command ends the event without the usual return hook. The eastern conversation stops at transfer 32 to 9FF. The next script and its other speakers remain for Phase 5. Natural visits, the full-party and inventory combinations outside these samples and end-to-end playthroughs remain for Phase 7.

Run `python3 -B -m unittest tests.test_recruits tests.test_voyages tests.test_town_choices tests.test_residents tests.test_batch tests.test_field_progress tests.test_checkpoint tests.test_event_rebuild` and `python3 -B -m tools.lunaria` with the retained captures. The IPS uses the unmodified Japanese v1.1 image.
