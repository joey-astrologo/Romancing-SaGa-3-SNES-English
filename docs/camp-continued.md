# The escort to Loanne

[Compare the camp windows](../work/camp-continued-review.html) · [Builder and verifier](../tools/camp_continued.py) · [Name renderer](../asm/camp_continued.asm) · [Tests](../tests/test_camp_continued.py)

This trial adds Steam line 61071 to Field. The speech follows Khalid’s reply about the Tornado. It has three pauses, two live names and a single scroll in a 224 × 64 window. The gallery compares all three pauses and the following reply.

| Pause | New rows in the window |
| --- | --- |
| 1 | How serendipitous! |
| 2 | I ask you stay behind<br>and accompany me to Loanne. |
| 3 | The four of you should be sufficient<br>escort for Monika. |

The fifth row pushes the first row off the screen. The longest row reaches pixel 191 of the 224 available. The game still handles the location and actor lookups with its original instructions. The renderer matches the parent event, return address, script limit, buffer length, spelling and current character position before drawing the default names in Bold. Monika’s last block includes the period. Only that block advances the return address past the original Japanese period. Edited names use their native glyphs and the native period.

## Controller replays

Snes9x starts each pair from power-on with blank FF save data. The Julian routes differ by one later A pulse. The verifier checks the selected hero, screenshot set and 71,020 paired samples of event, map, position, script cursor, limit and nesting depth. It checks both instruction sequences inside the new speech independently, including the draw stalls and the live expansions. Of 63 screenshot pairs, 47 match byte for byte. In the other 16 only the upper dialogue area changes. The white pixels in each changed window match the expected text masks.

| Hero | First two waits on both | Field final wait | Trial final wait | Advance on both |
| --- | --- | ---: | ---: | --- |
| Mikhail | 7,133 and 7,167 | 7,193 | 7,196 | 7,141 / 7,171 / 7,201 |
| Khalid | 24,203 and 24,237 | 24,263 | 24,266 | 24,211 / 24,241 / 24,271 |
| Julian | 26,453 and 26,487 | 26,513 | 26,516 | 26,461 / 26,491 / 26,521 |

Six non-drawing commands before the first pause and three before the second preserve those wait times. The third wait starts three frames later with the default name. A tap confined to those three frames could behave differently. The tested inputs all resume on the same frames. The first-depth name hook preserves the earlier fast path outside bank ED. An earlier version changed a later Khalid sample by one frame and was discarded.

## Assisted name checks

[Mesen](../tests/mesen/camp_continued.lua) redirects event 406 in Katarina’s room to event 852. This puts the window near the bottom of the screen. For the two edited cases the fixture temporarily sets actor 6 and a name while the game expands `4A 06`. It restores actor and name before drawing. These cases test the fallback rendering separately from character creation.

| Name bytes | Result | Field final wait | Trial final wait |
| --- | --- | ---: | ---: |
| A4 97 87 | Bold default | 12,784 | 12,787 |
| A4 97 88 | Same length, one glyph changed | 12,784 | 12,788 |
| A4 97 87 A6 A9 82 AE 8C | Full length, matching prefix | 12,789 | 12,793 |

The first two waits begin on 12,422 and 12,608. All three pairs resume on 12,582, 12,762 and 12,942. Checks cover the WRAM lookup bytes, renderer calls, saved returns, tile maps, patterns, pixels and unchanged subsequent supply grants through frame 16,500. The comparison uses native name pixels from the corresponding Field replay for edited names. It also verifies later [Loanne](camp-loanne.md) and [Monika](camp-guard.md) lookups.

## Storage and checks

The new body takes 153 extra bytes. Script 852 now begins at `ED:651F`. Its prefix moves earlier, the new speech starts at `ED:6801`, and the final wait at `ED:68D6` and every subsequent address stay fixed. The new renderer occupies `E1:5960–59FF` and its seven name masks occupy `E1:5C00–5DBF`. The existing jump at `FA:5B00` points to the new renderer. The builder checks these allocations against known ROM tables, parent changes and FF bytes. After this edit 4,231 bytes of [script storage](camp-next.md) remain across seven intervals.

There are 104 translated passages in 52 selected scripts. The 38 new draws bring the marker total to 1,253. Tests check all 3,072 directory entries, 1,189 primary and 64 additional markers, 1,784 patterned positions in a disposable test image, the IPS round trip, and unchanged neighboring scripts.

## Reproduction

```sh
python3 -m unittest tests.test_camp_continued
python3 -m tools.camp_continued
python3 -m tools.camp_continued --recheck work/camp-continued3
```

The standalone build starts with Field `2c6b9b92` and produces `b3f5838b`. Fresh replays print their directory. Supply that directory to `--recheck` to rerun verification and regenerate the gallery. Integration uses `camp_continued.build(parent)`, `cursor_map(trial)`, `run_variant(root, parent, trial)` and `verify(root, parent, trial)`. The optional `controls` argument to `run_variant` reuses Field captures after checking their image hashes. The verifier writes `request.json` in the replay directory.

For a quick check of a combined image, run `python3 -m tools.camp_khalid path/to/test.sfc`. It stops at frame 9,560 and checks the preceding sample for event 84E at the forest exit. Two earlier combined images diverged on this route even though the short opening replay succeeded. A successful exit alone gives no evidence about the later conversation.

The same comparisons passed on the integrated Atlas image `1a56d0ae`. The [combined report](../work/atlas3/camp/request.json) uses those replays and the original Field controls. Its controller and assisted schedules give the same results as the standalone translation.
