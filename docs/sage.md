# Sage verification

[Six-batch progress](../work/sage/progress.html) · [Before and after](../work/sage/aligned/index.html) · [Measurements](../work/sage/aligned/results.json) · [Story tracker](../work/story-map/sage/index.html) · [Hardware checklist](hardware-sage.md)

The private 8 MiB ExHiROM image has SHA-256 `ab79bde180049ab0ec4b70f2520f5a80ca83e8a42b8c61bfcc824d38cf5af3e1`. The 4 MiB Juniper Events preview and IPS are separate. The earlier Sage experiments under `combined` and `timed` are regression controls.

## What changed

- [Castle Leonid](sage-guest.md) completes event 4DD. Five Steam entries supply seven new pages. The introduction holds for 132 frames. The full walk starts at power-on and runs for 80,100 frames. Ten further runs include a slower reader and assisted name or party substitutions.
- [Julian’s action panels](sage-actions.md) cover Brusque Slice and Headsplitter. Only those 68 frames change in a comparison of 25,301 pictures. The party state matches on every sample.
- [Warehouse](sage-menu.md) covers the two headings, Store, Retrieve, page labels and item stats. Six assisted cases cover 11,631 states, 37 Warehouse screens and 48 screens after leaving. Additional captures check the blinking cursor and moving field sprites.

## Timing controls

The first bedroom trial changed the timing of Sarah’s first fight when named Luna. The first divergent battle exit occurred at frame 24,996, before the driver sent any different button. The [punctuation dispatch](../asm/sage_punctuation.asm) reuses the depth already in the accumulator. The corrected recording matches all 35,870 state samples and the entire field trace from Thyme.

The next trial put the bedroom lookup on a path used to draw numbers. The [regression](../tools/sage_inn.py) reproduces differences in 351 samples of a Myules quote and 361 of the party quote, including two changes to the interpreter cursor. The [final reader](../tools/sage_bedroom.py) selects 4DD on the second-depth path before the ferry loop. It preserves the original clock for unrelated numbers. All 24,135 inn frames and 27,398 party frames agree with the earlier evidence. The full checks also include nine Pidona room cases, four clue cases, 50,800 port frames and 28,160 wallet frames.

[Sarah with eight W’s](../tools/sage_timing.py) reaches the end of camp one frame earlier. Three screenshot times shift by one frame. The driver records three different A samples and the play clock ends two ticks ahead. The verifier pins both complete state logs and both event traces. It checks all 3,447 successive changes to party, flags and random state, all 5,302 distinct consecutive field steps and every picture in order. Sarah as Luna and this long-name case have separate controls.

Mesen captured [Squall without the cursor](../work/sage/aligned/spells/ordinary/command.png) and [with the cursor on repeat](../work/sage/aligned/repeat/ordinary/command.png). The [additional Thyme recording](../tests/mesen/sage_squall.lua) matches each full picture at 10591–10592 and 10593–10594 respectively. The battle data, input logs and label bytes match. All 80 spell brightness logs match Thyme byte for byte.

## Extent of testing

Thomas’s separate 137,415-frame Pidona route matches all 68 stills, 24 party samples, 13 victory times and the Pidona Jewel with 2,620 aurums. The 360 forest exit pairs agree, including the 74 pairs without an encounter. The suite also checks 3,072 selectors, 244,226 routing probes, 42 spells, eight formations, nine save writes, 27 reloads, six name imports and 24 companion imports across three emulator cores. Physical testing remains open.

The tracker counts 394 Steam records in 142 scripts. Recordings visit 154 scripts and 80 include English. [Opening research](../tools/sage_openings.py) matches 34 additional Japanese passages in 840, 842, 844 and 845. The matcher accounts for four initial breaks, two added breaks, two missing pauses and one missing full stop. It leaves the English source untouched. These matches remain outside the translated total.

## Recheck locally

With the supplied private files and recordings, run the following commands.

```sh
python3 -B -m tools.sage_preview --stage
python3 -B -m unittest tests/test_sage*.py
python3 -B -m tools.juniper_journal --preview
```

The [builder](../tools/sage.py) reconstructs each of the three comparison images and the combined cartridge. The [verifier](../tools/sage_checks.py) checks the recordings against their image hashes. Staging refuses a conflicting image. The last command independently refreshes the 4 MiB preview.
