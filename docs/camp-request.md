# The escort request

[Compare the camp windows](../work/camp-request-review.html) · [Builder and replay](../tools/camp_request.py) · [Name renderer](../asm/camp_request.asm) · [Tests](../tests/test_camp_request.py)

Steam line 60937 asks the party to take Monika to Podorui. It appears in the upper window of event 852, immediately before [the vampire reply](camp-podorui.md). Both names still use the game’s lookups.

| Input pause | New rows |
| --- | --- |
| First | Brave adventurers, will you not do me one<br>more service? |
| Second | I ask that you escort<br>Monika further north to<br>seek refuge in Podorui. |

The first translated row measures 222 of the 224 available pixels in Bold. The game automatically scrolls after the fourteenth block. Two Japanese rows from the preceding speech remain at the top until the next scroll. The second pause retains “more service?” over the three new rows. The complete request stays on screen as the lower speaker responds.

## Controller tests

The four Snes9x pairs use blank FF saves and identical inputs from power-on. Julian’s additional schedule delays a later A press. The verifier checks 71,020 paired samples of event, scene, position, script cursor, return limit and active state. It checks both instruction sequences independently inside the speech, including the scroll delays and work RAM expansions.

| Protagonist | Harbor waits | New waits | Both advance |
| --- | --- | --- | --- |
| Mikhail | 6,580 / 6,635 | 6,580 / 6,640 | 6,601 / 6,661 |
| Julian, both schedules | 25,900 / 25,955 | 25,901 / 25,960 | 25,921 / 25,981 |
| Khalid | 23,650 / 23,705 | 23,651 / 23,710 | 23,671 / 23,731 |

The forest routes hold the automatic scroll for one additional frame. Drawing the second part takes five extra frames. The original input pulses still advance both versions on the same frames. A tap confined to the extra drawing time could behave differently.

Of 83 controller screenshot pairs, 67 match byte for byte. Only the upper text area changes in the other 16. The first pair for each route also checks that both earlier rows are unchanged. The last two pairs check that the lower speaker and the background remain intact.

## Assisted checks

The [Mesen fixture](../tests/mesen/camp_continued.lua) redirects interaction 406 in Katarina’s room to event 852. Two edited cases temporarily supply a protagonist name for actor 6 when the game performs the lookup. They test the renderer independently of the name entry screen. The default spelling draws in Bold. Edited names retain the native glyphs. The English suffix starts on a block boundary, leaving a slightly wider space after the default name.

The first pause starts on frame 9,951 in both images and advances on 10,062. The full row’s last glyph at `ED:65CB` enters on 9,943 and returns on 9,945 after scrolling. The verifier checks that delayed return explicitly and checks the other 36 new markers with the ordinary single-frame rule.

| Name input | Harbor second wait | Trial second wait | Both advance |
| --- | ---: | ---: | ---: |
| Default spelling | 10,096 | 10,101 | 10,242 |
| Same length, last glyph changed | 10,096 | 10,101 | 10,242 |
| Eight bytes with the default prefix | 10,101 | 10,106 | 10,242 |

The verifier checks 3,097 original and 3,112 trial interpreter records across the three comparisons. Tests cover both name buffers, native and Bold renderer calls, saved returns, tile maps, tile patterns and screen pixels. They also check all other dialogue snapshots and the later supplies and guard events. The eight-byte case accounts for a skipped tile slot before the English suffix.

## Storage and reproduction

The script moves 134 bytes earlier to `ED:641A`. The earlier greeting renderer now checks the saved return at `ED:641F`. The request starts at `ED:6589`. Its Monika lookup returns to `ED:660D`, and the Podorui lookup returns to the original final wait at `ED:663E`. All subsequent script addresses stay fixed.

The 160-byte routine at `EF:3880` checks the script bank, event, end cursor, saved return, buffer length, spelling and character position. Its masks occupy `EF:3940–3B3F`. The [read and execution watch](../tests/mesen/camp_request_space.lua) saw zero accesses to the new allocations and their HiROM mirrors on Harbor during the 16,500-frame assisted route. That test covers one route.

The image has 108 translated passages in 52 selected scripts. There are 1,313 markers, including 472 in ED, and 3,970 FF bytes left in seven script intervals. CPU probes check 3,072 selectors, 24,576 primary positions and 4,096 extra positions. A separate disposable test checks 1,784 patterned marker positions.

```sh
python3 -B -m unittest tests.test_camp_request
python3 -B -m tools.camp_request
python3 -B -m tools.camp_request --recheck work/camp-request
```

The [standalone report](../work/camp-request/request.json) compares Harbor `3790d338` to `8cb2341b`. Fresh runs print a private output directory. Supply that directory to `--recheck` for a fresh verification and gallery. Integration uses `camp_request.build(parent)`, `cursor_map(trial)`, `run_variant(root, parent, trial)` and `verify(root, parent, trial)`. The optional `controls` directory allows a combined run to reuse the original Harbor controls after checking their image hashes.

The [combined Summit replay](../work/summit1/camp/request.json) on `9555ba06` passed those comparisons and the CPU checks. All 83 controller screenshots and the four field traces also match the standalone translation byte for byte.
