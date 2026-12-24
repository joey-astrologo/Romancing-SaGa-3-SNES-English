# The departure for Loanne

[Compare the camp windows](../work/camp-north-review.html) · [Builder and verifier](../tools/camp_north.py) · [Name renderer](../asm/camp_north.asm) · [Tests](../tests/test_camp_north.py)

Line 60918 explains why Mikhail must return to Loanne without Monika. The last two rows now scroll into [the escort request](camp-request.md) in English. The game looks up Loanne and Godwin using its original instructions and looks up Monika for the additional address in the Steam wording.

| Stop | New rows |
| --- | --- |
| First input | My retinue must make haste<br>and depart for Loanne. |
| Second input | Godwin will doubtless be waiting<br>for us with blade drawn.<br>Monika, I do not wish<br>to drag you into this any further, |
| Automatic | and must insist that you stay away<br>at all costs. |

The original Japanese scene has two input stops and a timed hold. Steam places its single explicit pause after “drawn.” The trial retains the two SFC inputs and the English wording. The second input falls at a comma so all four rows of the warning can be read before the next scroll. The final two rows stay on screen during the next request.

## Names and scrolling

The game still expands the four-byte place and five-byte character names. The builder checks the English name and spelling of each slot. For Godwin the English text comes from the local Unity field for character 48. The renderer checks the event, bank, end address, saved return, spelling, length and current glyph before drawing a mask. The four Loanne blocks complete a row started by the ordinary dialogue renderer. The five Godwin blocks begin a row that continues with six ordinary blocks. Composing the whole row before splitting it lets letters cross these boundaries without a large gap.

The Monika lookup reuses the [greeting’s comma handling](camp-advance.md). Edited names keep their native glyphs and punctuation. The English continuation begins at a block boundary, leaving extra space after the comma.

## Controller replays

Four Snes9x pairs start at power-on with blank FF save data. The second Julian route delays a later A press. The verifier checks 71,020 paired samples of scene, event, position and interpreter state. It validates the two different instruction sequences inside the edited speech, including the nested name calls and scroll stalls.

| Hero | First wait on both | Summit second wait | New second wait | Advances on both | Following scroll |
| --- | ---: | ---: | ---: | --- | ---: |
| Mikhail | 6,445 | 6,490 | 6,502 | 6,451 / 6,511 | 6,556 |
| Julian, both schedules | 25,765 | 25,810 | 25,822 | 25,771 / 25,831 | 25,876 |
| Khalid | 23,515 | 23,560 | 23,572 | 23,521 / 23,581 | 23,626 |

With the default name the second wait begins 12 frames later. The eight-byte name adds five more frames. A tap confined to this extra drawing time could behave differently. The final two lines take 22 frames to draw in English and ten in Japanese. Shortening the timed hold from 35 to 23 frames keeps the total at 45 and preserves the start of the next scroll.

Of 95 controller screenshot pairs, 79 match byte for byte. In the other 16, only the intended text area in the upper window changes. The verifier checks its foreground pixels against the Bold masks. The final comparison keeps the following request's two rows identical.

## Assisted checks

The [Mesen fixture](../tests/mesen/camp_north.lua) redirects interaction 406 in Katarina’s room to event 852. Two cases temporarily substitute names during the greeting and the new address. The fixture restores actor and name before drawing. It also records the Loanne and Godwin lookups.

| Monika | First wait on both | Summit second wait | New second wait | Advances on both |
| --- | ---: | ---: | ---: | --- |
| Default | 9,546 | 9,741 | 9,753 | 9,702 / 9,882 |
| One glyph changed | 9,546 | 9,741 | 9,753 | 9,702 / 9,882 |
| Eight bytes sharing the default prefix | 9,546 | 9,741 | 9,758 | 9,702 / 9,882 |

The timed hold starts at frame 9,892 on Summit and 9,904 in the trial. Both reach the next request at 9,927. Checks include saved returns, renderer calls, glyph buffers, tile maps, patterns, foreground pixels and subsequent supplies. The extra text changes which tile slots the next request uses. Pages 9 through 12 are checked against their expected layouts, including the different name lengths. Other tile snapshots are compared directly.

## Storage and reproduction

The script grows by 244 bytes and begins at `ED:6326`. Its greeting now returns to `ED:632B`. The departure text starts at `ED:6450` and the next request keeps its address at `ED:6589`. The 169-byte renderer begins at `ED:94C0` and nine masks occupy `ED:9580–97BF`. A [read and execution watch](../tests/mesen/camp_north_space.lua) on Summit logged zero accesses to the new allocations and their HiROM mirrors during the assisted 16,500-frame route. That evidence covers this route only.

The image has 109 translated passages in 52 selected scripts, with 1,373 markers including 532 in ED. The seven remaining script intervals contain 3,726 FF bytes. CPU probes cover 3,072 selectors, 24,576 primary positions and 4,096 additional positions. A disposable image exercises 1,784 patterned positions.

```sh
python3 -B -m unittest tests.test_camp_north
python3 -B -m tools.camp_north
python3 -B -m tools.camp_north --recheck work/camp-north
```

The [standalone report](../work/camp-north/north.json) compares Summit `9555ba06` to `3a8c7ffc`. Fresh replays print a private output directory. Use that directory with `--recheck` to verify the files and regenerate the gallery. Integration uses `camp_north.build(parent)`, `cursor_map(trial)`, `run_variant(root, parent, trial)` and `verify(root, parent, trial)`. The optional `controls` directory lets the combined runs reuse Summit recordings after checking their cartridge hashes.

The [combined Ridge results](../work/ridge1/camp/north.json) on `4f477159` passed the same checks. The verifier covered 3,112 original and 3,177 trial interpreter records in the three assisted comparisons. All 95 controller screenshots and the four traces match the standalone translation byte for byte.
