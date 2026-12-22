# Romancing SaGa 3 translation development

## 2026-12-22 — Four dialogue fonts for review

The [interactive comparison](work/font-review.html) shows the current pilot, Round, Book and Bold across 13 scenes. Each uses its own temporary integrated ROM. The 52 embedded images are native Mesen frames. The [review command](docs/regression.md#font-comparison) checks the control flow, name lookups, lettering and choice highlights. The three alternatives widen the narrow letters and punctuation. Thomas’s last line grows from 107 to 112 pixels including the outline, exactly filling its seven blocks. The longest menu line is 120 pixels in the new designs.

All 190 unit tests and 16 targeted Mesen replays passed. Each design produced 1,014 glyph reads across the four routes. Chrome loaded all images and passed the navigation and zoom checks at 500 and 1,280 pixels wide. The ROM and IPS in the private build folder retain their original hashes. No font has been selected yet. Repeat the wider compatibility tests on the selected design before updating the export.

## 2026-12-22 — Integrated event table and font storage

The [integrated trial](docs/integrated.md) runs both English scenes with the table selector and the relocated 128-slot font allocation. The playable SFC and IPS retain their previous hashes. The real event table stays at `FA:5E20`. The synthetic 593-entry table moved to `ED:6000` to avoid a 1,079-byte overlap with the font. The table-only and integrated images produced identical lookup logs for all 3,072 IDs with each table.

The [full regression run](docs/regression.md#run-locally) passed 442 cases and 2,701 visual checks plus four CPU sweeps. The 39 integrated pairs included 91 event selections and 3,546 glyph reads. Of 268 visual comparisons, 266 matched exactly. The locked door and the outcome after Wait showed other approved animation frames. All 18 saves and 126 restarts passed, preserving all 8 KiB on each reload. The expanded unit suite passed 183 tests in a separate run.

The separate [font capacity test](tools/font_slots.py) exercised all 128 slots with 507 reads and 30 matching visual checks across two Mesen replays. A one-pixel change to slot 127 failed the expected tile check. The alphabet still contains 36 distinct characters. Review the lettering with Joey before expanding it and adding a third translated event. Full-game storage safety and physical hardware remain open.

## 2026-12-22 — Table-driven event selection

The [selector trial](docs/selector.md) replaces the two hardcoded event checks with an 84-byte binary search and two seven-byte rows. The exported SFC and IPS remain unchanged. The current lettering is a prototype. Review the letter shapes and spacing with Joey in both scenes before committing to the final font.

Mesen executed the original pointer lookup with the new selector for all 3,072 IDs. Only `401` and `846` changed destinations. A separate synthetic table of 593 entries took at most ten comparisons per ID. Both sweeps checked register and flag restoration. Independent decoding from the three original pointer tables confirmed the results, including 347 empty slots. The pilot table location holds 68 rows. A larger permanent location still needs validation.

The [full run](docs/regression.md#run-locally) passed 373 cases and 2,286 visual checks plus the two CPU sweeps. The 39 paired runs matched the playable pilot on all 268 visual comparisons. The 15 Mesen pairs preserved 91 event selections and 3,546 glyph reads. All 15 save writers and 99 restarts passed, with each reload preserving all 8 KiB of the original save. A separate run including the eight additional selector tests passed all 175 unit tests. Next, run the table and larger font allocation together on one temporary cartridge.

## 2026-12-22 — Playable pilot and font storage trial

Run `python3 -m tools.build --latest` to refresh the two files in `build/latest-build/`. The [playtest guide](docs/playtest.md) covers Julian’s opening and Katarina’s room choice. The 4 MiB SFC matches the combined cartridge from the previous run. An independent read of all ten records in the 4,047-byte IPS reproduced that image from the headerless Japanese Rev 1 source. Snes9x matched ten opening captures on the exported SFC and three room captures on the patched copy. The export tests also cover preserving an existing save and rejecting an incomplete patch before replacing the ROM.

The [storage trial](docs/storage.md) moves the same 36 glyphs into an 8 KiB region with room for 128. This leaves 2,447 contiguous bytes after Julian’s script. The playable files retain the earlier layout. The space estimate covers 1,098 passages in 593 events. Candidate padding still needs investigation before use.

All 39 trial replays passed against the playable layout. The two sets of 15 Mesen traces matched byte for byte, including the order and timing of events. The observer recorded the same 3,546 glyph reads per image and rejected both deliberately swapped placements. Of the 268 paired visual checks, 267 matched exactly and the Wait outcome showed another approved animation phase. The checks use the recorded screen regions, so animation elsewhere in a full screenshot can vary.

The [full regression command](docs/regression.md#run-locally) passed 304 emulator sessions and 1,871 visual checks. All 12 saves and 72 restarts passed. Every reload preserved all 8 KiB from its writer. A separate run including the final four storage analysis tests passed all 167 unit tests. Physical hardware and later save points remain open. Next, test a table-driven selector for the two pilot events and verify all 3,072 lookups.

## 2026-12-22 — One English cartridge for the opening and room

The [combined cartridge](docs/combined.md) runs Julian’s nine pages and Katarina’s room choice on the same image. The scripts retain their tested addresses. A 59-byte selector at `FA:5800` routes events `401` and `846`. The shared drawing code moved to `FA:5AC0` to clear the room script. The font keeps the opening’s 33 glyphs and adds C, N and W. The build changes 3,951 bytes and preserves all 3,072 original event ranges and their contents.

All 39 paired replays matched the separate builds. The 15 Mesen traces covered 91 event selections and 106 binary tile captures. The other 24 cases checked startup with four SRAM fills, both name paths and both room outcomes on three cores. A separate fault test cleared one pixel in the shared lowercase e. The two render checks rejected the changed tiles in Julian’s first line and Katarina’s question.

Run `python3 -m tools.build` followed by `python3 -m tools.regression --combined --saves --references --font --relocation --battle --jobs 8`. The original separate builds remain available with `--finale` and `--english`.

The full run passed 156 unit tests, 235 emulator sessions and 1,456 visual comparisons. All nine saves and 45 restarts passed, including both directions between the combined and original Japanese images across every pair of cores. Each restart preserved all 8 KiB of its input save. Of the 268 paired visual checks, 266 matched the separate builds exactly. The Wait outcome and locked door each showed an existing approved animation phase. All 302 embedded images and the gallery controls passed in Chrome at 1240 and 500 pixels wide.

The current placement leaves 15 bytes between the opening script and mask data and room for just two additional glyphs after the masks. Audit storage and test a larger placement before expanding the pilot. Physical hardware testing and English name entry remain open.

## 2026-12-22 — English opening on four emulators

The [opening compatibility tests](docs/opening-cores.md) replay Julian and a renamed Sarah on bsnes 115, bsnes2014 Accuracy and Snes9x. Each run matched the reviewed Mesen images for all nine pages and the clouds in event `848`. Accuracy and Snes9x each passed 40 work RAM checks, including both name scripts, their return addresses and the transfers on frames 1942 and 2152. Standard bsnes provides video evidence only. The Julian and renamed Mesen schedules now run 130 frames longer to reach the clouds. The earlier button inputs, nine page captures and handoff timing stay intact.

Three additional cold starts per route and core matched all 180 reference frames. Clearing a single pixel of the capital H in an isolated test image made all three cores reject the laughter frame at (117, 153). In the full run the live Mesen images for Julian’s pages 3 and 7 differed from the fixed references only in the animated light at the far left. All three cores matched the fixed images exactly after color and resolution conversion. The cartridge hashes are unchanged.

Run `python3 -m tools.regression --finale --saves --references --font --relocation --battle --jobs 8`. The full run passed 149 unit tests, 166 emulator sessions and 1,041 visual comparisons. The gallery has 284 embedded PNGs. All controls and images worked in Chrome at 1240 and 500 pixels wide. The opening and room remain separate cartridges. The next step is to audit where the two builds share storage and code before combining them.

## 2026-12-22 — All seven opening speeches in English

The [complete opening](docs/finale.md) adds the group’s laughter and Julian’s rain line. Both fit in their original windows. The renderer still uses the game’s three speech tails and leading newline for the laugh. The rain line uses two rows. All 28 dispatches for the last two speeches retain the frame slots from the five-window build. On Julian’s usual input schedule the pauses land on frames 1826 and 1887. The transfer to `848` stays on frame 1942.

The width table moved to `FA:5A80` after the default-name masks. All 33 characters fit, leaving the renderer room for two more speech ranges. The expanded event occupies 913 bytes and has 15 bytes left before the font masks. The timing checks cover all nine pages, the saved end address on the name stack and the later tavern branches. Clearing one foreground pixel of the capital H in an isolated copy failed the expected tile check.

Two full runs flagged the selection portraits for Julian’s layout preview and Thomas’s Japanese route. A Japanese timing probe sampled frames 482–494 for each protagonist. The observer now takes selection screenshots on frame 488 for the first roster page and frame 490 for the second. The approved images and all controller inputs are unchanged.

The fresh run passed 144 unit tests, 160 emulator sessions and 979 visual comparisons. The complete opening contributed ten Mesen sessions and 143 comparisons. An independent check of all eight replays that enter the opening confirmed the lettering, speaker tails, original tile data for the preceding pages and transfer to `848`. Of 836 previous comparisons, 831 matched the preceding run exactly. The remaining five showed approved animation poses at the locked door or after Wait. The gallery contains 204 embedded PNGs. All selectors and images worked in Chrome at 1240 and 500 pixels wide.

Run `python3 -m tools.build` and `python3 -m tools.regression --finale --saves --font --relocation --battle --references --jobs 8`. The complete opening cartridge has only run on Mesen. The three-core room and save checks still use the separate room cartridge.

## 2026-12-22 — Sarah and Thomas speak in the upper window

The [new cartridge](docs/upper.md) draws the first five speeches of event `846` in English. Sarah’s question takes two rows above Ellen. Thomas replies in three rows and keeps the upper window through both lower name pages. All 50 dispatches in the two translated speeches use the original frames. On Julian’s route Sarah pauses on frame 1589, Thomas on 1662, and the game enters `848` on 1942.

Sarah’s 135-pixel first row fills all nine tile slots. Adding a newline after the automatic wrap scrolled the first row away and delayed the pause by two frames. The compiler now lets the game wrap and uses blank draws to preserve timing. Thomas’s text moves the lower window’s first slot from 24 to 25. A capture three frames into the first name pause missed the final stroke of “called” even with the correct tile patterns. Capturing on the fifth frame matches the earlier cartridge, one frame before the earliest confirmation. A separate one-bit fault in Sarah’s capital S failed the first tile comparison.

The first full run caught the same early capture in the previous name build and a 14-pixel change in a sign during the renamed dialogue. A stress replay also caught Sarah changing pose on the original name screen. A clean Japanese replay reproduced both sprite poses. On both English builds the reviewed sign phase was stable from frames 2051 through 2056 in the timing probes. Moving the entry screenshot to 956 and the renamed scene to 2053 keeps the existing full-screen references and the original input frames.

Another run flagged the edges of Thomas’s coat on his Japanese star selection screen. A clean Japanese replay reproduced both poses. The [startup references](tests/mesen/japanese.json) now allow those two exact hashes on that screen. The portrait mask stayed the same size. The earlier and later frames outside those two poses still failed comparison.

Julian’s paired selection screenshot now uses frame 488. The clean game with the same power-on state reproduced the previously flagged third portrait on frame 490. Moving the sample inside the earlier pose keeps the existing image hash.

Run `python3 -m tools.build` and `python3 -m tools.regression --upper --saves --font --relocation --battle --references --jobs 6`. The final full run passed 136 unit tests, 150 emulator sessions and 836 visual comparisons. Ten sessions added 127 checks for the upper windows. Of the previous 709 comparisons, 706 were identical and three used reviewed animation phases on Wait and Thomas’s star selection screen. All 184 embedded images and the [gallery controls](docs/regression.md#local-gallery) passed at 1240 and 500 pixels. Only Mesen has run this opening build. The room and save tests use separate cartridges.

## 2026-12-22 — Sarah’s name in the English opening

The [fifth window](docs/name-window.md) now uses the shared two-page layout from the remaster study. The second page executes the original name command. Sarah’s default name draws in English, and a player who enters eight Japanese characters sees all eight. The name and the end of the sentence stay together. Thomas’s upper window remains in Japanese throughout. Three of the seven opening speeches now run in English on this temporary cartridge.

The name buffer starts at `7E:D56D`. Its saved return address is `FC:E2B9`, the newline before the last English row. The test checks the table lookup, Sarah’s player record with the default name, and an eight-byte name with the same first two bytes. A separate two-byte substitution drew the expected Japanese glyphs. Clearing a visible bit in the default name failed the first tile check.

Four independent Japanese replays used the same extra reading time on Ellen’s storm and name speeches. They reproduced the full recorded sequence from `848` through the tavern, including the one-frame differences at `849` and `84A`. The checks use the exact measured frame on each route.

Run `python3 -m tools.build` followed by `python3 -m tools.regression --name-window --saves --font --relocation --battle --references --jobs 6`. The full run passed 128 unit tests, 140 emulator sessions and 709 visual comparisons. The ten new sessions added 119 comparisons. Of the previous 590, 587 were identical and three used approved Wait or locked-door animation phases. All 174 embedded images and the [gallery controls](docs/regression.md#local-gallery) passed at browser widths of 1240 and 500 pixels. Only Mesen runs the opening cartridge. English name entry, other emulators for this build and hardware checks remain open.

## 2026-12-22 — Ellen’s two-page storm speech

The [storm cartridge](docs/storm.md) adds both English pages of Ellen’s reply after Julian’s English sentence. The game closes and reopens her lower window with the original position and tail. The two pages use nine and 19 blocks respectively. The 26 glyphs now have their masks in bank FC. The opening grows to 611 bytes. The five later windows still use Japanese.

One press advances the page and a second lets Sarah speak. The regular replay reaches event `848` at frame 1882. Waiting an extra second before advancing reaches the same event at frame 1942. The lower tile map and patterns remain unchanged under Sarah’s question. The existing eight-character name still comes from the player’s entry.

On the original Japanese ROM, delaying confirmation by 60 frames reproduced both later name screenshots exactly, including a 14-pixel change in the scenery. Four independent Japanese tavern replays also reproduced the slightly different transition times at `849` and `84A`. The tests keep exact expectations for each route.

Run `python3 -m tools.build` followed by `python3 -m tools.regression --storm --saves --font --relocation --battle --references --jobs 6`. The full run passed 120 unit tests, 130 emulator sessions and 590 visual comparisons. All ten storm traces matched, including eight two-page replays and two neighboring routes. Of the previous 503 comparisons, 499 were identical and four used approved Wait or locked-door animation phases. The [gallery](docs/regression.md#local-gallery) has five new comparisons. All 164 embedded images and the controls passed browser checks at 1240 and 500 pixels. The storm build has only been tested in Mesen.

## 2026-12-22 — First English sentence in Julian’s opening

The [opening cartridge](docs/first-line.md) draws the remaster’s first sentence in two 73-pixel rows. This test uses its own 14-character subset of the font. The selector and renderer are separate builds from the earlier room experiment. The next six windows, both name paths and every command outside the translated speech retain their Japanese bytes.

The ten blocks of lettering reached the pause three frames early. Three trailing empty blocks restored the original timing. The game reaches the pause on frame 1288 with normal name entry and 1619 with the longer name entry sequence. The [renderer checks](tests/mesen/first_line.lua) capture all 108 tiles and record the width reads. A deliberate one-bit error in the punctuation mask failed the tile comparison.

The first full run flagged 14 background pixels at the far left during the fixed-name scene. A separate replay of the original game reproduced both complete images on frames 1590 and 1591. Moving the capture to frame 1586 kept the original full-screen hash. A preview also returned a stale Japanese image. The layout runner now holds the first preview for six frames and most of the others for five. A stress run still returned a stale frame once during the short custom-name pause, where only three frames are available before restoring the Japanese tiles. The suite continues to reject stale images. An intermediate capture at frame 1312 included the blinking confirmation arrow. Frame 1308 reproduced the reviewed panel exactly.

Run `python3 -m tools.build` and `python3 -m tools.regression --first-line --saves --font --relocation --battle --references --jobs 6`. The final run passed 112 unit tests, 120 emulator sessions and 503 visual comparisons. All nine opening gameplay traces and all seven English panels matched. Of the 463 previous checks, 460 were identical. The other three used reviewed animation phases for Wait and the locked door. All 154 images in the [gallery](docs/regression.md#local-gallery) and their controls passed browser checks at widths of 1240 and 500 pixels. This opening cartridge has only been tested in Mesen.

## 2026-12-22 — Julian’s Japanese opening runs from a new address

The [bank FC trial](docs/opening-relocation.md) moves all 459 Japanese bytes of event `846` to `FC:E060`. The temporary cartridge changes exactly 501 bytes and preserves all 3,072 original event ranges and payloads. The Japanese input, the earlier room relocation and the English room cartridge retain their original hashes.

Nine paired Mesen traces matched on every frame after mapping only the moved pointers. The suite reached all 110 opening records and checked 1,546 opening steps across seven entries into `846`. Two other routes check the neighbors. Mikhail enters `845` through `849` and continues to `852`. Khalid enters `847` and continues to `84A`. Both use ordinary controller input. A separate negative test pointed the selector back at the old copy. Mesen rejected the first stale read at `FC:1399` on frame 833.

Of 33 pairs of screenshots, 30 matched pixel for pixel, including the seven windows and both name paths. The three exceptions came from Thomas’s tavern answer and Ellen’s request and follow-up. Their lettering and window outlines matched, and all three relocated frames exactly reproduced the previous Japanese run. The [gallery](docs/regression.md#local-gallery) includes 16 selectable opening comparisons. All 144 embedded PNGs and the controls passed browser checks at widths of 1240 and 500 pixels.

Run `python3 -m tools.build` followed by `python3 -m tools.regression --opening-relocation --layout --saves --font --relocation --battle --references --jobs 6`. The full run passed 104 unit tests, 111 emulator sessions and 463 visual comparisons. Of the previous 415 checks, 414 matched the last run exactly. The Wait outcome in the room font preview used an approved animation phase.

## 2026-12-22 — Julian’s opening in English, layout study

The [opening study](docs/opening-layout.md) measures the seven original windows at 144 × 48 pixels and previews the official English in Mesen memory. Ellen’s storm speech needs two pages. The name sentence fits with Sarah but needs a second page with the eight-byte name used in the Japanese replay. The preview leaves the seven original pauses intact. The English cartridge for Katarina’s room still builds byte for byte.

Thirteen new glyphs bring the combined alphabet to 36. The event estimates are 666 bytes with a one-byte Latin encoding or 879 bytes with the room block format. The latter plus the 2,340-byte font would leave 196 bytes in the candidate FC space before any new code. The next test will keep the opening in Japanese while checking relocation.

Run `python3 -m tools.build` followed by `python3 -m tools.regression --layout --saves --font --relocation --battle --references --jobs 6`. The full run passed 96 unit tests, 100 emulator sessions and 415 visual comparisons. Of 389 previous comparisons, 385 were identical and four used approved animation phases in the locked door and Wait scenes. The two preview runs matched all 218 Japanese glyph positions and both event sequences. Julian’s cold starts differed by one frame before the first preview. The renamed Sarah traces matched exactly.

The [gallery](docs/regression.md#local-gallery) starts with ten comparisons and row measurements. All 120 embedded images, controls and width indicators passed browser checks at 1240 and 500 pixels.

## 2026-12-22 — Save and restart after Prepare

The [save suite](docs/savegame.md) creates six real slot-one saves and checks 18 fresh restarts across bsnes, bsnes2014 Accuracy and Snes9x. All nine Japanese-to-English combinations reached the English prompt and both answers after leaving and re-entering the room. Each restored room matched its source, and all 18 loads preserved every SRAM byte. Accuracy and Snes9x passed 56 work RAM checks. Standard bsnes provides file and screen evidence.

Two 8 KiB save files differed by six bytes. Moving Select from frame 9470 to 9471 on the original Japanese Snes9x route reproduced the Accuracy variant exactly. The tests pin both complete Japanese files. No personal saves are used.

Run `python3 -m tools.build` followed by `python3 -m tools.regression --saves --font --relocation --battle --references --jobs 6`. The full run passed 89 unit tests, 98 emulator sessions and 389 visual comparisons. The first console summary counted only the 74 sessions scheduled before the save tests. The corrected summary counts all entries in `results.json` and was checked against both reports. Of 275 previous comparisons, 274 stayed identical. The Japanese locked door used its previously reviewed alternate animation frame.

The [gallery](docs/regression.md#local-gallery) opens with five Snes9x comparisons following one Japanese save. All 100 embedded images and the controls passed checks at 1240 and 500 pixels.

## 2026-12-22 — English cold boots and choices on three cores

The [compatibility suite](docs/english-cores.md) checks the temporary English cartridge on bsnes, bsnes2014 Accuracy and Snes9x. All 12 boot cases matched the paired Japanese frames using FF, 00, 60 and seeded mixed SRAM. Six separate FF replays used controller input from power-on. All 18 full screens matched the reviewed English Mesen captures at the original five bits per channel. Accuracy and Snes9x also passed 24 work RAM checks. Standard bsnes exposes only the video and a private SRAM file to this worker.

The first run exposed variation in the roster portraits, red highlight and two animated background details. Frame 296 reproduced the original roster hash across all eight selections. Separate Japanese replays reproduced the background differences. The [visual checks](docs/regression.md#animated-details) accept two exact frames for the Mesen Wait outcome and locked door. The libretro checks use a single reviewed Mesen reference per screen at a fixed animation phase.

Run `python3 -m tools.build` followed by `python3 -m tools.regression --english --font --relocation --battle --references --cores --jobs 6`. The full rerun passed 83 unit tests, 74 emulator sessions and 275 visual comparisons. Of 221 earlier comparisons, 219 stayed identical. The Wait outcomes for the English cartridge and the memory preview each differed only in seven background pixels. The gallery now includes 90 captures. All selectors and the image proportions passed browser checks at widths of 1240 and 500 pixels.

## 2026-12-22 — First English cartridge test

The [temporary English cartridge](docs/english-cartridge.md) draws Katarina’s prompt and both options in event `401` using a 201-byte 65816 routine and 23 proportional characters. The English replays use a read-only observer for the text and tiles. Both highlights match the earlier layout preview. The original ROM remains unchanged. The runner discards each temporary image after testing.

The shorter prompt initially accepted a confirmation five frames early. A stock wait command restores the original pause on frame 9152. The second row starts one frame earlier and the menu accepts input one frame later. Both selections dispatch on frame 9275. Both outcomes, the two blocked returns and the neighboring door match their Japanese counterparts.

Run `python3 -m tools.build` followed by `python3 -m tools.regression --english --relocation --font --battle --references --cores --jobs 4`. The full run passed 77 unit tests, 56 emulator sessions and 221 visual comparisons. All 212 previous comparisons remained unchanged. Spanish business images remain diagnostic. Five Mesen sessions used the English test cartridge. The libretro boot matrix still covers the original Japanese game.

The [offline gallery](docs/regression.md#local-gallery) opens with eight cartridge comparisons. All 70 embedded images and the selectors were checked at desktop and narrow widths.

## 2026-12-22 — Room font and English layout preview

[The dialogue font study](docs/dialogue-font.md) follows 25 Japanese glyphs through 750 ROM reads, two-bit graphics, window scrolling and the red selection palette. The proportional pilot lettering measures 119, 113 and 117 pixels for the remaster prompt and choices. All three fit within 128 pixels of the 144-pixel row. The game uses eight blocks per choice during the isolated English preview.

Run `python3 -m tools.build` followed by `python3 -m tools.regression --font --jobs 3`. Pass the printed directory to `python3 -m tools.gallery` to see both highlights. The two preview runs load finished tiles in Mesen after the menu opens. The source cartridge, prompt before the pause and script are Japanese.

The full run passed 71 unit tests, 51 emulator sessions and 212 visual comparisons, including the optional English business reference. All 206 earlier visual comparisons remained unchanged. Both preview traces matched the original frame by frame. Spanish business captures remain diagnostic. The gallery contains 54 embedded captures.

## 2026-12-22 — Japanese relocation trial

[Event `401` runs across banks](docs/relocation.md) in a temporary Mesen cartridge. The trial redirects the room from `FB:08B4` to `FA:5840` and changes 112 bytes including the checksum. All 3,072 original event ranges and their contents remain intact. The first visit, both choices, both early returns and the neighboring events are checked. Event `402` is an isolated interaction.

The builder reports 2,089, 7 and 3,415 consecutive `FF` bytes after the three script pools. Their availability outside the tested routes remains uncertain. The [modeled sample](docs/feasibility.md) alone grows by 29,001 bytes, so we will need a wider storage plan.

Run `python3 -m tools.build` followed by `python3 -m tools.regression --relocation --battle --references --cores --jobs 3`. Use the [gallery command](docs/regression.md#local-gallery) for the before and after views.

The full run passed 66 unit tests, 49 emulator sessions and 206 visual comparisons, including the optional English business reference. Spanish captures remain diagnostic. All five relocation traces matched on the same frames. Only the five relocated Mesen sessions used the temporary cartridge.

## 2026-12-22 — Katarina’s room choice

[Event `401`](docs/dialogue.md#the-choice-in-monikas-room) rebuilds all 70 bytes as 24 records. The earlier search already covered the 33 text bytes. The other 37 bring total reconstruction to 69,171 distinct bytes. Both this event and Julian’s opening now use the same [assembly and storage checks](tools/event.py).

Run `python3 -m tools.build` followed by `python3 -m tools.review --event 401 --instructions`. The `--dialogue` replays check the first visit, both choices and two isolated cases that change one flag each. The [test guide](docs/regression.md) explains the coverage report. The local gallery opens with this room, the two highlights and their outcomes.

The full run passed 59 unit tests, 43 emulator sessions and 196 visual comparisons with both optional fan references. Spanish business captures remain diagnostic. The ordinary choices covered 22 of 24 room records together. The isolated exits added one each. A separate check tried all 17,850 single-byte substitutions in the 70-byte event. The reader and writer rejected 13,095. The remaining 4,755 produced different event digests.

## 2026-12-22 — First complete Japanese event

[Julian’s opening](docs/opening.md) now has a complete reader and writer for all 459 bytes. Run `python3 -m tools.build` followed by `python3 -m tools.review --event 846 --instructions` to inspect the 103 commands and seven speech records. The earlier partial rebuild already included the 138 speech bytes. Adding the remaining 321 brings total coverage to 69,134 distinct bytes.

The regression runner assembles the Japanese emulator input from the saved records, rebuilds both boundary words and checks equality with the original. The Mesen trace checks party setup across four protagonists, movement arguments, individual text reads, Sarah’s name and the handoff to `848`. The local gallery includes the reconstructed sequence. The [test guide](docs/regression.md) covers the commands and optional comparisons.

## 2026-12-22 — Translation feasibility

The [pilot assessment](docs/feasibility.md) recommends using the remaster for English wording and verifying each match against the SFC event. Of 1,666 unique byte matches, 1,182 have an English lead. Within that group, 547 have nearby support and no current flags. The modeled English script needs 51,065 bytes for a sample of 22,064 original bytes. This estimate excludes unknown encodings and extra layout costs.

Run `python3 -m tools.build` followed by `python3 -m tools.assessment`. Open the private `work/feasibility.html` to inspect the nine review groups, both language columns and storage estimates. Counts are also available in `work/report.json`. Use `python3 -m tools.review --flag overlap` or `--flag reference_token` for individual records.

The full regression run passed 44 unit tests, 41 emulator sessions and 194 visual comparisons with both optional fan references. Spanish business images remain diagnostic. The Japanese pilot still needs a combined name and choice example, normal routes to the isolated events and a full event round trip.

## 2026-12-22 — Reused dialogue

[The Sinon tavern replay](docs/tavern.md) covers six protagonist routes through event `84A`. Julian’s request has two different openings, a shared ending containing Ellen’s name and two possible continuations after Thomas replies. The builder now reconstructs 68,813 distinct bytes. The six route pairs are stored separately from the 1,666 contiguous unique candidates.

Run `python3 -m tools.review --line 59720` to see the paired alternatives and their SFC offsets. Use `python3 -m tools.review --repeated` to compare other repeated Japanese entries with multiple English renderings. The current remaster has 183 repeated dialogue groups with English prose. Of those, 82 differ in English wording or formatting. No translation is automatically selected.

The `--dialogue` option adds six tavern replays to the previous seven dialogue cases. The [coverage matrix](docs/regression.md) describes the masks, branch checks and gallery command.

## 2026-12-22 — Business interface

The [Pidona replay](docs/business.md) connects SFC company 89 with remaster entry 90, Pidona Fisheries. It checks company selection, price and fee display, confirmation, the opening bid and a contribution from Hans Trading. The Japanese run ends with 83,076 raised. It stops before a purchase. Use `python3 -m tools.review --company 89` to inspect the name pair.

Eleven new glyphs bring the decoder to 838. Of 536 business messages, 255 now have one candidate and 30 have multiple candidates. Across the event script, the builder finds 1,544 unique dialogue candidates and 122 unique choice candidates in 1,100 events. The partial rebuild reproduces 68,792 distinct bytes.

Use `--business` for the Japanese replay. The optional `--references` flag includes it and both fan patches. The Spanish replay checks state and renderer addresses while keeping the garbled screenshots for diagnosis. See [the regression guide](docs/regression.md) for the comparison limits.

## 2026-12-22 — Skill descriptions and combat

The [Tomahawk pilot](docs/skill-help.md) verifies skill 56, help slot 39 and remaster ID 57. Run `python3 -m tools.review --skill 56` to inspect both language pairs and ROM locations. The new lookup adds 256 reconstructed bytes, bringing the byte-identical partial rebuild to 68,427 bytes. The database exposes 145 SFC skill-to-help links. Of those, only Tomahawk has a live combat and menu check.

The `--battle` option includes both the Miss and Stun replay and a separate Tomahawk replay. The [gallery instructions](docs/regression.md#local-gallery) describe how to rebuild the annotated screenshots.

## 2026-12-22 — Dialogue and branching

[Dialogue traces](docs/dialogue.md) now cover both sources of Sarah’s name, both choices in Katarina’s event `401` and three states of townsman event `716`. The townsman tests run in isolation. The name and choice replays use normal controller input from reset.

The revised builder recognizes 827 glyphs. Two additions came from matching the rendered text with the actual script reads. The first line of 63203 wraps automatically on SFC. Its remaster cells remain intact and the match carries the flag `sfc_auto_wrap`. Current totals are 1,538 unique text candidates and 121 unique choice candidates across 1,096 events. The partial Japanese rebuild reproduces 68,171 distinct bytes. The tables below retain the initial measurements for comparison.

## 2026-12-22 — Japanese gameplay baseline

Run these commands from the project root. The first command rebuilds the private database. The second runs the unit tests, Mesen openings and dialogue, the opening fight and three additional emulator cores.

```sh
python3 -m tools.build
python3 -m tools.regression --dialogue --battle --business --cores --jobs 3
```

The regression suite needs Pillow and Mesen. The optional core checks use the local macOS RetroArch libraries. See [test setup and coverage](docs/regression.md) for paths, shorter commands, reference review and limits. The [battle graphics inventory](docs/battle-graphics.md) identifies the shared tile in Miss and Stun.

## 2026-12-22 — Source extraction and first SFC alignment

The supplied remaster has paired scripts. The local builder reads them directly, builds a searchable SQLite database and checks a partial Japanese ROM reconstruction in memory. The extraction counts below come from static analysis.

### Running the tools

Run from the project root with Python 3.9 or newer. The builder and review commands use the standard library. Install Pillow and WLA-DX for the tests. Both `wla-65816` and `wlalink` must be on the command path. These commands have been tested on Python 3.9.6.

```sh
python3 -m tools.build
python3 -m unittest discover -s tests -v
python3 -m tools.review --event 846
python3 -m tools.review --event 401
python3 -m tools.review --line 59231
python3 -m tools.review --status ambiguous --limit 5
python3 -m tools.review --category companies --limit 3
python3 -m tools.review "Julian" --limit 5
```

Event IDs and ROM offsets shown by the review command are hexadecimal. Script lines start at 1. The label and preceding command are clues to context. They can point to an internal branch or a window command rather than the actual speaker.

Place the headerless 4 MiB Japanese Rev 1 ROM directly inside `roms/` with an .smc or .sfc extension. Its SHA-256 is `3efa91f18cc6cd012bc213ff421813c113df51e62f68180cc54c782f21616897`. The known English and Spanish ROMs are optional for comparison. The remaster inputs are `roms/remaster/resources.assets` and both `data.idx` and `data.bin` inside `roms/remaster/StreamingAssets/`. The reader pins these files by SHA-256. The assets identify Unity 2017.4.28f1. The exact commercial build number is unknown.

Each successful build replaces `work/rs3.sqlite` and `work/report.json`. Keep edits and review decisions elsewhere. The JSON includes the input manifest and counts. The database contains commercial text and must stay private. The project directory has no Git repository yet. The root .gitignore excludes inputs, working data, builds and saves.

### First measurements

| Check | Result |
|---|---:|
| Streaming archive entries checked | 9,835 |
| Selected Unity text assets retained | 18 |
| Original event script rows retained | 87,246 |
| Shared keys across 33 indexed groups | 3,681 |
| Narrative IDs present in both languages | 579 |
| SFC event IDs, including 347 empty ranges | 3,072 |
| Fixed slots with consistent Japanese and available English | 1,624 of 1,943 |
| Candidate glyph mappings | 825 |
| Distinct ROM bytes reconstructed | 68,076 of 4,194,304 |

The 5,997 grouped script blocks include debug content, choices and control-only sequences. A single candidate requires an encodable sequence present once in the grouped script and once within the SFC event ranges. It can still be a substring or occur in a command. Some hits lack English text. Counts measure search results, not translation completion.

| Outcome | Text blocks | Choices |
|---|---:|---:|
| Unique candidate | 1,536 | 120 |
| Repeated or ambiguous | 240 | 300 |
| Used to seed the encoding | 4 | 0 |
| No byte match | 960 | 357 |
| Unknown glyph | 958 | 288 |
| Unsupported directive | 514 | 23 |
| Too short | 161 | 61 |
| No Japanese text | 475 | 0 |

1,656 unique candidates span 1,094 SFC events. Of these candidates, 702 have support from at least one nearby match under the same label. Another 177 ambiguous blocks have at least one such location. No candidate has been approved automatically. Check the flags before editing, including the 29 unique candidates without plain English text.

### Pilot findings

- Event `846` contains seven consecutive matches in the opening. The four anchors precede three additional hits. Line 59231, at file offset `3C1509`, moves a character name inside the English sentence. Preserve the variable when reflowing.
- A separate event, `401`, contains both choices at lines 62406 and 62408. The new traces above verify both choices and a separate state-dependent NPC.
- Business text yielded 202 single candidates and 28 ambiguous entries among 536 records. General help yielded 11 single candidates and six ambiguous entries among 185 records. These comparisons remove whitespace only. Many remaster skill descriptions add targeting information or change wording. Test those against the SFC ability IDs and mechanics before editing.
- Item slot 64 disagrees between two remaster sources. Slots 246–249 differ from the SFC and look like replacement content. Preserve the SFC slots pending review.

### Next milestone

Test the [complete opening](docs/finale.md) from power-on on bsnes, bsnes2014 Accuracy and Snes9x. Check all nine pages, both name paths, the speech tails and the handoff to `848` against Mesen. Keep separate hashes for the room and opening cartridges until their selector and renderer are combined. English name entry remains a separate task.

Keep ordinary routes to the townsman and business event, a combined name and choice scene, later saves and overwrites, graphics inventory, a complete event parser, a wider English character set and hardware testing on the checklist.

See [format notes](docs/formats.md) for the offset map, evidence and review queries.
