# Regression testing

Keep a verified Japanese playthrough for each translated feature. Run the same player actions on the English build, allowing extra time for text. Compare the important game state at each checkpoint and review the English layout separately. The main suite uses a byte-identical Japanese Rev 1 image with [event 846](opening.md) and [event 401](dialogue.md#the-choice-in-monikas-room) reassembled from SQLite. Optional fan ROM comparisons cover the business interface.

## Run locally

Use Python 3.9 or newer with Pillow installed. The unit tests assemble the English drawing routine, so install WLA-DX and put `wla-65816` and `wlalink` on the command path. The local environment has Python 3.9.6 and Pillow 11.3.0. See [the input requirements](../DEVELOPMENT.md) and run from the project root.

```sh
python3 -m tools.build
python3 -m unittest discover -s tests -v
python3 -m tools.regression
python3 -m tools.regression --combined --saves --relocation --font --battle --business --jobs 3
```

Both regression commands run the unit tests first. The shorter command runs 11 Mesen sessions. The longer command runs 233 sessions. The separate builds add 16 dialogue cases, five English room cartridge replays, nine first-line replays, ten storm replays, ten live name replays, ten upper window replays, ten complete opening replays, five room relocation replays, 11 opening relocation sessions, two room font previews, two opening layout replays, two combat replays, one isolated business replay and 60 libretro sessions. The [combined cartridge](combined.md) adds 15 Mesen and 54 libretro sessions. The `--combined` option includes `--finale` and `--english`. The `--finale` option includes `--upper`. The `--upper` option includes `--name-window`. The `--name-window` option includes `--storm`. The `--storm` option includes `--first-line`. The `--first-line` option includes `--layout` and `--opening-relocation`. The `--saves` option includes `--english` and `--cores`. Each of `--english`, `--font`, `--layout`, `--opening-relocation` and `--relocation` includes `--dialogue`. Add `--references` to include the English v0.30 and Spanish v1.0 business replays for 235 sessions in total. This flag implies `--business`. A missing emulator, a skipped unit test, a modified source ROM or a missing comparison fails the requested run.

For all 442 gameplay, boot and save runs plus four exhaustive Mesen lookup tests, run

```sh
python3 -m tools.regression --integrated --directory --storage --saves --references --font --relocation --battle --jobs 8
```

- Set `MESEN_BIN` to the Mesen executable if it differs from `/Applications/Mesen.app/Contents/MacOS/Mesen`. The runner uses the Lua test runner.
- Set `RS3_CORES` to the directory containing `bsnes_libretro.dylib`, `bsnes2014_accuracy_libretro.dylib` and `snes9x_libretro.dylib`. The default is `~/Library/Application Support/RetroArch/cores`. The tested versions report bsnes 115, bsnes2014 Accuracy v094 3c1394e and Snes9x 1.63 af870e0.
- Each session has its own temporary home, ROM copy and SRAM. Generated captures, traces and test saves stay private under `work/regression-*/`. No personal save is needed.

## Coverage matrix

| Area | Current automated evidence | Next coverage |
|---|---|---|
| Source data | Archive bounds, both languages, ambiguous matches, command arguments, pointer ranges, overlapping unique matches, [source and storage estimates](feasibility.md), overflow, two complete events, [room relocation](relocation.md), [opening relocation](opening-relocation.md) and exact patch boundaries | Additional events, larger programs, safe storage and hardware |
| Boot | Japanese on Mesen and three libretro cores with FF, 00, 60 and seeded mixed SRAM. [English cold boots](english-cores.md) on the same three cores with all four fills | Physical hardware and other game revisions |
| Saves | [Nine saves and 45 restarts](savegame.md) in slot one after Katarina chooses Prepare, with all nine core combinations in both directions between Japanese and the [combined build](combined.md). The [font relocation](storage.md), [event table](selector.md) and [integrated](integrated.md) trials together bring the total to 18 saves and 126 restarts | Other slots, overwriting, later progression and FXPak Pro |
| Protagonists | All eight through selection, default name, star, profile and first event pointer | Alternate stars and weapons, every opening through first free movement |
| Dialogue | [Seven English opening windows](finale.md) on [four emulators](opening-cores.md), [Julian’s English sentence](first-line.md), [Ellen’s two-page speech](storm.md), [Sarah and Thomas in the upper window](upper.md), [English layout previews](opening-layout.md), [Sarah’s fixed and eight-byte custom names in English dialogue](name-window.md), both outcomes and two isolated early returns in Katarina’s room, the neighboring locked-door event, three isolated townsman states and [six routes through the tavern](tavern.md). See [dialogue evidence](dialogue.md) and the [English cartridge trial](english-cartridge.md) with its [tile preview](dialogue-font.md) and [both choices on three cores](english-cores.md) | Cancellation, combined name and choice in one scene, in-town replay and repeated dialogue at different entrances |
| Battle | Two popup masks, 15 sprite glyphs, a status graphics block and [Tomahawk targeting, WP and damage](skill-help.md) | Label animation and clipping, enemy and player targets, damage, rewards and status recovery |
| Menus and minigames | Character creation and Ellen’s Tomahawk technique description | Inventory, shops, equipment, formations, techniques, spells, descriptions and army |
| Business | [Pidona Fisheries](business.md), company and prompt addresses, fee, rival bid, estimate and funds raised | Normal unlock, cancellation, final payments, ownership, persistence and English layout |
| Story and release | Opening milestones only | Route and quest matrix, outcomes, endings, credits, proofread English, SNES and FXPak Pro playthrough |

The 233-session command compares 1,447 images or regions. The separate builds account for 1,032 comparisons across 98 Mesen opening checks, 40 first-line checks, 87 storm checks, 119 live name checks, 127 upper window checks, 145 complete Mesen opening checks, 60 full opening frames on the three cores, 48 checks in the bank FC relocation sessions, 26 checks in the two opening layout replays, 34 additional dialogue checks, nine English cartridge checks, six checks during the font preview runs, nine relocated scenes or regions, 72 core boot frames, 18 full English room frames on those cores, 24 save and 90 restart screens, two battle labels, nine Tomahawk checks and nine business screens. The combined build adds 154 Mesen checks, 114 core boot and scene checks and 147 save and restart checks. The optional English reference adds nine more for 1,456. The storage, directory and integrated trials each add another 415, bringing the full count to 2,701. Spanish checks the renderer calls and game state. Its screenshots are diagnostic only. Some checkpoints repeat with different SRAM fills. These totals count comparisons. Some scenes appear more than once.

Mesen writes and reads back 8 KiB of SRAM before the first instruction. The bsnes2014 and Snes9x workers check the injected memory buffer. Standard bsnes uses a private SRAM file and checks the resulting size. Its in-memory contents are not observable through this worker. The separate `--saves` cases verify persistence through an actual restart.

The battle, business and additional dialogue scenarios use [a Mesen power-on snapshot](../tests/mesen/power-on.mss). It was captured with `emu.createSavestate()` at the reset vector before the first game instruction on a private ROM copy. It contains randomized emulator startup memory. The test pins its digest, initializes work RAM with a repeating pattern and supplies FF cartridge RAM. The popup replay uses controller input through frame 13,600. A second replay continues to frame 16,760 for Tomahawk and the technique menu. The three isolated townsman checks also set an event selector and story flag in RAM. They test the event interpreter separately from the route to the NPC. Independent cold starts vary by a frame or more, enough to change which actions occur. The snapshot is emulator-specific. If a new Mesen build breaks compatibility, repeat the reset capture and review the event order, video RAM and both frames before accepting any replacement.

## Animated details

The Mesen roster capture uses frame 296. Cold starts placed the reviewed pose on frames 292–297 or 293–298 in timing probes. Frame 300 sometimes captured the lower portraits moving. The test keeps the original full-screen hash.

The selection screenshot uses frame 488 for Julian, Thomas, Mikhail and Khalid, and frame 490 for Sarah, Ellen, Monika and Katarina. On a clean Japanese replay, all four first-page choices matched their approved images throughout frames 485–489. All four second-page choices matched throughout frames 489–493. This keeps the capture away from the portrait animation without changing the button sequence or expected images.

On Thomas’s star selection screen, the walking sprite sometimes extends two pixels beyond each side of the existing portrait mask. Two exact hashes cover the poses seen at frames 682–687 and 688–692 of a clean Japanese replay. Only 28 pixels differ outside the mask. The hand cursor, star list and all other labels remain covered by both hashes.

The eight-character entry capture uses frame 956. The clean game showed all eight characters with the reviewed walking pose on frames 953–961 in a timing probe. A stress replay at frame 960 caught the next pose. The reference still checks all 512 × 448 pixels.

On the two cartridges with the English name sentence, the first page is sampled five frames after the pause. A three-frame capture sometimes missed the last stroke of the last word despite correct VRAM. The renamed player’s second page uses frame 2053, inside the stable background phase seen at 2051–2056. The earlier sample at 2050 sometimes caught a different brightness on 14 pixels of the sign. Neither change moves a button press or relaxes a pixel comparison.

The fixed-name capture uses frame 1586, inside the pause from 1578 to 1592. A probe reproduced two phases of a 14-pixel background detail at the far left on frames 1590 and 1591. The original full-frame reference remains unchanged.

The Wait outcome and neighboring locked-door images each have two accepted full-screen hashes in [dialogue.json](../tests/mesen/dialogue.json). They differ only by a brightness step in seven pixels in the upper right after Wait or 15 pixels above the door message. Every pixel of each alternative remains checked. The choice highlight has its own existing rule that preserves the row, shape and consistent red color as it pulses. The three libretro cores use one exact full-frame reference per screen, including the highlight.

## Complete opening event

The main suite reconstructs event `846` and the two cumulative pointer words before running Mesen and the selected cores. Check `rebuilt_event` in `results.json` for the event digest, size and number of records reached. Ordinary Julian, Thomas, Sarah and Ellen boots together must reach all 110 records. The `step` rows in `trace.tsv` check the interpreter address and byte, the service arguments in work RAM and the event handoff. The other trace checks still verify the selected name source and window timing. The original screenshot expectations remain unchanged.

## Opening relocation

`--opening-relocation` runs the [bank FC experiment](opening-relocation.md). The two extra original replays cover Julian’s seven windows with a fixed reset and Mikhail’s route through event `845`. Seven existing dialogue runs supply the other baselines. Each of the nine moved runs must match the Japanese command sequence and frame numbers, pass its visual references and avoid the old script bytes. Review `opening_relocation` for complete frame differences outside the checked regions, the two neighbor counts and coverage of all 110 records.

## First English opening line

`--first-line` adds nine Mesen sessions on the [temporary opening cartridge](first-line.md). Seven runs verify Julian’s English panel against the layout preview, 108 live tile patterns and all block positions. Mikhail and Khalid must avoid the English renderer. Compare the complete frame sequence, including both name paths and subsequent event transfers. See `first_line` in the private results file for the cartridge audit and pause frames. The 40 comparisons include 33 standard scenes or regions plus seven English ink masks.

## Ellen’s two-page storm speech

`--storm` runs [the two-page cartridge](storm.md) on the nine existing routes and an additional delayed-confirmation replay. Eight sessions display both English pages and compare the lower window with the preview when Sarah speaks. The two neighboring routes must match the earlier cartridge exactly. The 87 checks include 55 existing checkpoints and 32 additional comparisons for Ellen and Sarah. See `storm` in the results for the pause, input and transfer frames. The two later name captures use [separate full-frame references](../tests/mesen/storm.json) obtained by delaying the Japanese confirmation.

## The live name in English dialogue

`--name-window` adds ten Mesen sessions on the [name cartridge](name-window.md). Eight enter the scene and verify two pages with the original name command. The 119 comparisons include 87 checkpoints from the earlier build, 16 lower-window lettering checks and 16 upper-window checks against Thomas’s Japanese reference. The [new references](../tests/mesen/name-window.json) cover the changed speech and the two full-screen name captures. See `name_window` in the results for input and handoff frames, `name.tsv` for the source, player ID, saved cursor, buffer and name mask reads, and `first/lead.png` and `first/name.png` for both pages. The two neighboring routes must match the storm build exactly.

## Sarah and Thomas in the upper window

`--upper` adds ten Mesen sessions on the [five-window cartridge](upper.md). Each trace is paired with the corresponding name test. Eight runs check 50 upper speech dispatches on their original frames, the two upper panels against the English previews and the simultaneous lower panels against the previous cartridge. Both name pages must preserve Thomas’s entire tile map and patterns. The remaining two sessions test neighboring events. The 127 comparisons include the 119 checkpoints from the name trial and eight additional captures of Thomas alone. See the [reference hashes](../tests/mesen/upper.json), `upper` in the result file and the captures in `mesen-upper-*/first/`.

## Complete English event 846

`--finale` adds ten Mesen sessions on the [complete opening cartridge](finale.md). Eight enter the scene. The 145 comparisons include the 127 checkpoints from the previous build, 16 additional lettering checks for laughter and rain and two full screens after the fade into `848`. Each replay checks all nine pauses, the two final panels and their speech tails, the relocated width table, the name return and the transfer to `848`. The two neighbors must have identical traces. See `finale` in the result file, the [new references](../tests/mesen/finale.json) and `mesen-finale-*/first/` for the page captures.

## English opening layout

`--layout` adds two [isolated Mesen replays](opening-layout.md) on the original image. The runner checks the existing 14 Julian and two renamed Sarah references again. It also compares ten preview captures with the [reviewed English ink masks](../tests/mesen/opening-fit.json) and checks all 218 Japanese glyph positions, the seven pauses and the order of gameplay events. The proposed page breaks appear only in the preview. For the width and storage estimates, see `opening_fit` in the private results file.

## Complete room event

The runner also rebuilds the 24 records and both pointer words for `401`. The `room_event` report gains `records_reached` when running with `--dialogue`. All 24 record starts must occur across `wait`, `prepare`, `blocked-actor` and `blocked-story`. The first two use normal input. The last two change one flag in work RAM on the second visit to reach distinct early exits. See the [room trace](dialogue.md#the-choice-in-monikas-room) for details.

The checker follows the saved layout and compares the order of script reads, flag checks, menu counts, screenshots, selection, transfers, inline returns and final state. A `transfer` marks the operand read by the event selector. An `inline` marks the return handler for an end command. A text record counts once at its first fetch even though the checker verifies each glyph address. Record coverage does not imply execution of every operand or the second end byte in each inline pair.

## English cartridge

`--english` adds five paired Mesen sessions with the [temporary English cartridge](english-cartridge.md). Wait and Prepare must match the [prompt reference](../tests/mesen/cartridge.json), the [reviewed English options](../tests/mesen/font.json) and the original outcomes. A read-only observer checks the drawing routine’s width reads and captures graphics memory. The two blocked exits and the neighboring door must keep their Japanese behavior and never enter the English renderer.

The runner checks the timing of each choice against its Japanese replay, including the two known one-frame differences during menu construction. The `english` report records the build and matched cases. The emulator preview runs separately when requested with `--font`.

Combining `--finale` and `--cores` adds six [opening replays](opening-cores.md). Each compares all nine English pages and the clouds in event `848` with [Mesen references](../tests/mesen/core-opening.json). Accuracy and Snes9x also check 40 work RAM samples each across the two name paths. Standard bsnes supplies visual evidence only. See `finale.cores` in the result file.

Combining `--english` and `--cores` adds the [English compatibility tests](english-cores.md). Each core runs four additional boot cases with the English cartridge, then Wait and Prepare from cold starts with FF SRAM. The boot cases use the same reviewed hashes as the Japanese boots. The two room cases compare complete frames with [full-frame references](../tests/mesen/core-room.json) from the reviewed English Mesen sessions. Both corresponding Mesen runs must also pass independently. The `english.cores` report lists all 18 new sessions. Running `--cores` alone retains the original 12 Japanese boot cases.

## Combined cartridge

`--combined` builds [both translated events](combined.md) from the same verified input. The runner compares all 15 Mesen traces and the captured tiles with the corresponding separate cartridges. With `--cores` it checks 24 more paired sessions, including both name paths, the transition to `848`, both room choices and all four SRAM fills. See `combined.pairs` and the `*-combined-*` cases. The combined cartridge uses the original visual references for each scene.

## Experimental font placement

`--integrated` includes `--combined` and runs the [relocated font and event directory together](integrated.md). It adds the same 15 Mesen pairs, 24 core pairs and 30 save sessions as the directory trial, plus two CPU sweeps under `integrated.sweeps`. Including `--directory` also compares both sets of lookup logs byte for byte. After a successful combined run, use `python3 -m tools.font_slots "<run directory>"` to exercise all 128 font slots. Those two extra Mesen replays and 30 visual comparisons are counted separately.

`--directory` includes `--combined`. The [table selector](selector.md) adds two exhaustive CPU tests covering every event number with the two pilot entries and 593 synthetic entries. These tests appear under `directory.sweeps` outside the gameplay case count. It also adds 15 paired Mesen replays, 24 more on the three cores with `--cores`, and 30 save sessions with `--saves`. See `directory.pairs` and `saves.directory`. Running both trials in one command compares each separately with the playable image.

`--storage` includes `--combined`. It compares the relocated renderer and glyph data with the playable layout on 15 Mesen replays. Add `--cores` for 24 paired libretro replays. Add `--saves` for those replays plus three writers and 27 restarts. These options add 69 runs and 415 visual checks to the full combined suite. See [placement, estimated space and limits](storage.md). The storage experiment never overwrites the [playable files](playtest.md).

## Saving and resuming

`--saves` adds 24 [save sessions](savegame.md) after the compatibility tests. Each writer uses Select, Up and two confirmations to save in slot one. Each reader starts in a new process with that writer’s SRAM, restores Katarina, leaves the room and returns to the prompt. Both directions are checked on each core. Every Japanese writer also supplies the English replay on each other core.

With `--combined --saves`, three additional writers and 27 readers verify the combined image against itself, the Japanese game and the room build. See `saves.combined`.

Check the source case, SRAM digests, full frames and work RAM observations before accepting any new [save references](../tests/mesen/savegame.json). The two reviewed files came from the unmodified Japanese game. Opening the menu one frame later on Snes9x reproduced the six differing bytes in the Accuracy sample.

## Dialogue font and selection

The ordinary Wait and Prepare replays verify the original font codes, cursor, 750 ROM reads, tilemap, patterns, selection colors and visible ink. `--font` adds two [isolated layout previews](dialogue-font.md) on the Japanese image. The runner checks the English options against [separate reference hashes](../tests/mesen/font.json). The prompt and outcome retain the Japanese expectations. Both preview traces and the original graphics before substitution must match their paired Japanese runs. The `font_preview` report records widths, bytes and matched cases.

## Cross-bank replay

`--relocation` includes `--dialogue` and runs five additional Mesen sessions on a [temporary cartridge](relocation.md). Each uses the same inputs and reviewed Japanese images as its unmodified counterpart. The runner validates the trial addresses and compares the two traces including frame numbers. The `relocation` report lists the exact byte changes, original ranges checked and matched pairs. The Japanese boot tests on the three libretro cores use the original image.

## Review a failure

1. Open the run directory printed on the first line. Read `unit.log` for unit failures or `results.json` for the affected emulator and SRAM. A failure during setup can occur before a report exists.
2. Compare the case’s `run.log`, Mesen `trace.tsv` or libretro `core.json`, PNGs and `observed.json` with the previous good run. Check the first divergent event or frame. For combat see [the tile and frame inventory](battle-graphics.md) and `effects.txt`.
3. Reproduce the issue with the same inputs. Retain a failure test for the bug. Inspect each intended visual change before editing the [opening and battle hashes](../tests/mesen/japanese.json), the [dialogue hashes](../tests/mesen/dialogue.json), the [Tomahawk hashes](../tests/mesen/tomahawk.json) or the [business hashes](../tests/mesen/business.json). The runner never rewrites them. Keep future English build references separate from the fan patch captures.

The star selection masks only the animated portrait. The inn comparison uses its upper 80 rows. The seven opening dialogue comparisons use individual window regions. The extra dialogue tests compare full name and outcome screens, with crops for the choice prompt, options and townsman windows. Highlighted letters pulse red. The comparison normalizes the red intensity within the option rows while retaining each colored pixel and checking the selection index independently. Combat compares all opaque label pixels at known coordinates across consecutive samples. Animation outside these regions and extra pixels in transparent areas still need review.


The six tavern replays each check Julian’s request, Thomas’s answer and a later conversation. They compare white lettering and pale yellow window outlines across the full frame. This retains the speaker tails while excluding the moving background behind the translucent boxes. The trace independently checks names, flags and branch destinations.

For Tomahawk the test checks opaque battle menu pixels against moving scenery, the cursor row whenever the glove is visible, target labels, the full call and damage frames, and the two-line help panel. The axe comparison checks the 133 colored pixels near the fairy in any of four quarter-turn orientations. Separate combat samples verify the selected target, the single WP spent and both enemies’ HP before and after the attack.

Business comparisons mask the blinking scroll arrow on the picker. During bidding they retain the top and bottom text panels. On the funding screen they retain the command text and the company list with its estimate. This keeps the moving background and coins out of the comparison. The isolated scenario and RAM checks are documented in [the replay notes](business.md).

## Local gallery

After a successful run with `--combined`, `--finale`, `--upper`, `--name-window`, `--storm`, `--first-line`, `--opening-relocation`, `--layout`, `--english`, `--font` or with both `--battle` and `--dialogue`, pass the run directory printed on the first line to `python3 -m tools.gallery`. The command rebuilds `work/screenshots.html` with embedded copies of the original PNGs and English captions. Include `--business` for six Japanese business screens or `--references` for those screens and the two fan patch comparisons. With `--english` the gallery includes eight comparisons between the Japanese and English cartridges. Add `--cores` for five moments shown on all four emulators. With `--saves` it shows a Japanese save being resumed on both cartridges. With `--combined` the first section shows both translated scenes, and `--saves` adds comparisons from the combined save tests. With `--finale --cores` two sections compare both name paths on four emulators. The `--finale` section shows both closing pages and nine numbered comparisons with the original Japanese. With `--upper` five comparisons show Sarah’s question, Thomas’s answer and both name paths. With `--name-window` five comparisons cover Sarah’s name, the original name screen and the continuation. With `--storm` five comparisons cover Ellen’s two English pages and the later scenes. With `--first-line` the gallery includes five comparisons from Julian’s cartridge test. With `--layout` it includes ten Japanese and English comparisons from the seven opening windows. With `--opening-relocation` it shows 16 paired views of the opening, the two name sources and the neighboring routes. With `--font` it includes two separate preview comparisons and the width of each line. With `--relocation` it includes eight selectable relocation comparisons. With `--dialogue` alone it shows the original room, choices, outcomes and an isolated blocked case. Julian’s opening and one tavern frame per tested route follow. Keep it with the private test outputs.

## Font comparison

Run `python3 -m tools.font_review --jobs 8` after the normal database build to regenerate [work/font-review.html](../work/font-review.html). It embeds 52 original 256×224 Mesen captures. The browser changes the visible window and zoom. It never redraws the text. The [four alphabets](../tools/lettering.py) cover the 36 characters used by the pilot. Full alphabet design awaits visual review.

The [comparison builder](../tools/font_review.py) starts with the integrated image. For each face it repacks the opening and room lettering, widths, glyph masks and the two default name blocks. The pilot must repack byte for byte. The new shapes have their own pixel references derived from the source glyphs. Existing screenshots and reviewed hashes stay intact.

The 16 additional Mesen runs replay Julian, renamed Sarah, Wait and Continue preparations for each face. Each draw must match its expected width addresses, sequential mask reads and tile data. The trace comparison maps the variable-length lettering blocks by position in the draw sequence and checks each marker against the compiled bytes. It then compares every recorded frame and the remaining commands against the pilot. The comparison also checks both name logs byte for byte. The temporary run directory contains `results.json` with measured widths, checksums, hashes and read counts. These tests cover the pilot scenes on Mesen. Approval and wider compatibility checks are separate.
