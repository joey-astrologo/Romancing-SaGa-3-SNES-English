# Romancing SaGa 3 translation development

## 2026-12-25 — Julian’s two pub visits

[Controller gallery](work/pepper-walk/paired/index.html) · [Route and tests](docs/pepper-walk.md)

Four power-on runs compare Mint and Pepper with Julian’s default name. The first two refusals at the palace let Julian leave for the pub. Both visits use 493. The player recruits Sarah on one recording and Ellen on the other, with matching return frames and party data. All 23 English windows passed, including Sarah’s reversed placement. The 511 Steam entries in 177 scripts stay unchanged.

Two more [power-on recordings](work/pepper-walk/orders/index.html) confirm Julian reaches both 490 and 492 through ordinary play. These runs supply controls for the next Loanne choices. The scripts for Thomas and Khalid as protagonists remain separate checks.

## 2026-12-25 — Pepper pub choices

[Gallery](work/pepper/paired/index.html) · [Notes](docs/pepper.md) · [Overall estimate](work/cumin/progress.html)

Julian’s explanation to Ellen now covers the Princess Guard, both answers and the invitation. The three new scripts bring the trial to 511 Steam records across 177 scripts. Both decisions and the live name passed 72 comparisons. The bank 53 marker table moved to 69:9800 to leave the possible reference at 67:AB60 alone. All 146 new markers and 3,072 event lookups passed. Another 18 Sarah visits matched Carob. The two pub trials add 16 entries in five scripts while the overall estimate remains about 38%.

## 2026-12-25 — Carob pub choices

[Gallery](work/carob/paired/index.html) · [Notes](docs/carob.md) · [Overall estimate](work/cumin/progress.html)

Scripts 483 and 493 add five Steam entries on Mint. Julian’s fallback needs Steam’s manual pause to prevent the choices from overwriting his reply. The assisted replays cover both callers and outcomes, including typed Julian, JulianA and eight W’s with the original comma. The 120 pairs agree on gameplay and return to control over 123,780 frames per build. The 500 records in 174 scripts include experimental work. Cumin’s eight-opening ledger stays separate. Keep Chervil and Juniper Events available while the two provisional Sorrel layouts await review.

## 2026-12-25 — Mint bow menus

[Both skill orders](work/mint/final/index.html) · [Recording notes](docs/mint.md) · [Overall progress](work/cumin/progress.html)

The first timing issue came from the three-cell weapon change. A second affected FD:2DC4. Restoring the original clock readings at both exits fixed Ellen’s route. Moving part of the delay past the tile copies on the reverse-order redraw kept Sarah’s later fights in sync. The code selects paths by command and layout. No character or encounter checks were added.

Both builds agree on the tracked gameplay fields across 541,143 frames. The 112 short recordings match their power-on counterparts. Ten checkpoint runs verify the shortcut and restored lettering. The 47 Mesen draws return on the same frame, with 19 differences within the frame. Six width checks agree. Retain Mint for further development while the four-cell cases and the two Sorrel layout decisions remain open. The trial still has 495 Steam story entries across 172 scripts.

## 2026-12-25 — Chive bow commands

[Before and after](work/chive/paired/index.html) · [Test notes](docs/chive.md) · [Overall estimate](work/cumin/progress.html)

Isolating the seven-cell menu restored the three full controller routes. The last two rows now show Rapid Volley and Id Break. Twenty shorter recordings match the corresponding power-on logs and isolate the 580 different work RAM samples on Ellen’s route. Four cancellations restore the translated names. All 32 Mesen draws return on the same frame, with three differences within the frame. Width measurement stays untouched.

The estimate remains about 38% of total effort. Story coverage remains 495 Steam entries across 172 scripts in the trials. Keep the wider Caper experiment separate and retain the playable Chervil and Juniper Events builds.

## 2026-12-25 — Caper command positions and fifth-row shortcuts

[Comparison](work/caper/verified/index.html) · [Measurements and reproduction](docs/caper.md)

The short lists need a fifth cell for the full Bold spellings of Shadow Weave and Brusque Slice. Both skill orders, the other sword commands and eight B returns passed local checks. The 65,000-frame diagnostics still diverge on the three routes. The combined image stays on hold.

The fifth-row Defend and Flee correction also works independently. Its one-byte change and revised checksums passed 541,143 power-on frames with byte-identical field logs and 58 matching screenshots. Two more recordings exercise both fifth-row shortcuts and verify the restoration after B. Keep the independent image as the parent for subsequent work.

## 2026-12-25 — Caraway battle commands

[Four commands in play](work/caraway-commands/joined/index.html) · [Test notes](docs/caraway-commands.md) · [Overall progress](work/cumin/progress.html)

Longbow, Id Break, Shadow Weave and Knee Split now follow their measured positions. B after Defend or Flee uses a separate renderer. Restoring the selected row through the same guards prevents Japanese from returning. Earlier versions altered subsequent encounters, including after changing weapons. Adjusting the drawing time restored the three power-on routes through Julian’s pub. The final comparison covers 541,143 frames per image, 67 screenshot pairs including shortcut checks and 15 assisted Mesen cases. Intra-frame timings still differ. The playable builds remain unchanged.

## 2026-12-25 — Three walks to Julian from power-on

[Before and after](work/cumin-walk/index.html) · [Controller checks](docs/cumin-walk.md) · [Overall progress](work/cumin/progress.html)

Thomas, Sarah and Ellen now reach Julian from their own openings on both Cumin and the travel trial. The three pairs cover 541,143 frames per build. All 27 English windows match the Bold font. Sarah has one more advance for “I get it.” All three return to play on the same frame with matching party and quest outcomes. The only differences in the final pictures are 46 background pixels for Thomas and four for Sarah.

Sarah’s command panel still shows Japanese for the bow and Id Break. Keep the capture for comparison with the next battle changes. The three walks leave the experimental total at 495 Steam entries across 172 scripts. The standard and playable images remain unchanged.

## 2026-12-25 — Shared travel plans in Loanne

[Eight speaker versions](work/cumin-travel/final/index.html) · [Replay evidence](work/cumin-travel/final/results.json) · [Technical notes](docs/cumin-travel.md)

The 490 and 492 replies use Steam lines 50600 and 50658. Their nested place and character substitutions need the depth-two return. The corrected reader preserves the clock counts for all eleven earlier successful substitutions. All eight new ones pass.

A separate return shifted 16 menu highlights by one frame. A shared pause and newline fixed all 24 menu comparisons. Removing an unnecessary jump in Ellen’s version restored the final background animation. All 114 pairs finish with identical pictures and party data. In 24 pairs the three-line response takes two additional scroll frames inside the exchange. The two early fire and shelf differences are documented.

The assisted studies bring the experimental total to 495 records in 172 scripts. Keep the earlier build and the controller coverage figures unchanged. Next, verify the pub paths from the protagonists’ own openings and translate the surrounding menus.

## 2026-12-25 — Sarah and Ellen at the Loanne pub

[Before and after](work/cumin-sisters/paired/index.html) · [Test notes](docs/cumin-sisters.md) · [Progress](work/cumin/progress.html)

Seven Steam records cover 48A, 48B, 48D and 48E on top of the Thomas study. Julian’s “I get it.” takes a separate advance as in Steam. The invitation after the 48E return stays inactive. The two shared travel replies remain Japanese in this comparison.

All 96 paired conversations agree on party data and the return to play. The 672 English windows match the Bold masks. The earlier palace walk and 16 Thomas visits replay identically. These assisted branches stay separate from the current playable build.

## 2026-12-25 — Cumin regression checks and Thomas at the Loanne pub

[Combined evidence](work/cumin/paired/extended.json) · [Timing analysis](docs/cumin.md) · [Thomas comparison](work/cumin-thomas/paired/index.html) · [Pub replay](docs/cumin-thomas.md)

The combined trial passed 12 boot configurations, nine saves, 27 reloads, 24 battery imports and 360 forest exits. The target-only control reproduces all 36 Sunshine brightness offsets and twelve differences at the target reader in four further spell replays. The command and announcement checks remain in place for Squall.

The separate Thomas trial renders 50361 and 50382 in event 489. It uses the existing palace keyboard renderer so the ellipsis fits after one wide letter or eight. All 176 English window comparisons pass. The test changes the speaker flags and name at the table. A natural visit from Thomas’s route remains open.

## 2026-12-25 — Cumin integration and opening coverage

[Progress by area](work/cumin/progress.html) · [Four paired comparisons](work/cumin/paired/index.html) · [Opening tracker](work/story-map/cumin/index.html) · [Reproduction](docs/cumin.md)

The private 6ae016fb trial combines the Loanne pub, Pidona doorman, army awards and three target names over Sorrel AB. The four control ROMs each omit one change. The earlier strategy data explains a different Khalid memory digest from frame 35,890. All 19,700 samples through the first field frame agree with the corresponding independent army recording.

The first Mesen item pass missed 17 entries into the relocated target reader. The new hook logs ED:6070 directly and compares the incoming registers with FE:AADA. Eight replays passed with 988 data files and 31 exact frame comparisons. The final Dust draw has a two-clock difference recorded in the test. The private cartridge and IPS in the standard build folder remain Juniper Events.

The opening tracker now covers the 532 continuation and Julian’s conversation after Ellen joins. It excludes the assisted absence reply and alternate pub speakers from visits. The latest trial has 14 more Steam records in five more scripts than Chervil. The estimate of about 38% covers the entire game and final testing.

## 2026-12-25 — Thomas’s house and the targeting panel

[Doorman gallery](work/pidona-home/speaker/index.html) · [Replay instructions](docs/pidona-home.md) · [Battle target comparison](work/sorrel-target-trial/proof/index.html) · [Target evidence](docs/sorrel-targets.md)

The private Pidona study applies three exact Steam records to events 532 and 533. It keeps the original bypass for Thomas and enters the English text only when the doorman speaks. The checker covers 19 paired visits, 54 English windows, four follow-up routes and 9,225 previously supported name cases. The Thomas replay matches all 137,415 frames. Earlier attempts changed a forest encounter and overwrote two bytes of the old prefix graphic. Both issues have regression coverage.

The separate targeting study covers Caldawing, Archanoid and Helldiver. Evil Ogre needs more room. All 96 focused tests passed across Pidona, the shared speaker, the pub, army notices and battle targets. The Cumin experiment combines the four changes over Sorrel with a separate control for each. Chervil remains the playable trial.

## 2026-12-25 — Sorrel integration and project progress

[Overall report](work/chervil/progress.html) · [Combined trial](work/sorrel/guarded/AB/campaign/index.html) · [Verification and replay](docs/sorrel.md) · [Visited scripts](work/sorrel/audit/index.html)

The private 58a82016 experiment combines Loanne, two army victory awards and four growth notices. The ordinary victory route missed a dispatch problem that affected 204 unrelated growth cases. The replacement matches all 450 original cases and 18 intended changes across six actors. Four Sparkling Mist recordings isolate a horizontal timing difference in 54 brightness writes during vertical blank. All values, frames and scanlines match. The verifier checks each offset and rejects unrelated changes.

The playable Chervil trial includes the approved 134 and 101 frames for Robin and the Minstrel. Since Nutmeg, the ledger has grown from 359 Steam entries in 130 scripts to 470 entries in 160. The weighted estimate is 37.5% of total effort, rounded to 38%. Sorrel remains separate pending layout decisions. Of 64 visited scripts without English entries on Sorrel, five contain lettering, 19 call other scripts without direct lettering and 40 have neither. The doorman at Thomas’s home accounts for two of the five. His three Steam matches include one alternative for Thomas’s absence. The ordinary visit reaches his room. A separate test changes the Thomas flag at frame 28599 and reaches the absence reply. Both captures are in the audit.

The regression run passed 266 tests. The subsequent 16 focused checks passed, including incomplete-record rejection, the two Pidona branches, local report links and reapplying the standard IPS. These runs overlap. No new console build was staged.

## 2026-12-25 — Sorrel army study

[Before and after](work/sorrel/awards/index.html) · [Loanne window comparison](work/chervil-scene/windows.html) · [Battle message comparison](work/coriander-battle/layout.html)

The Chervil army study 1024c8fa applies the recorded 84638cfb strategy reader to the two hooks and two checked mirror ranges. The first custom-name trial changed a later battle result. The replacement restores the two wins on the original Luna input. The new recordings match the isolated correction over both campaigns, 88 pictures and 8,430 checkpoint samples. The typed and default Khalid frames match. Slots 32 and 42 have English awards. The other nine tested IDs still use the original renderer. All three integration tests passed. Run `python3 -B -m tools.sorrel_army` to verify the recordings and rebuild the gallery. This study is outside the Chervil ROM.

## 2026-12-25 — Chervil

[Project report](work/chervil/progress.html) · [Screenshots](work/chervil/cage/index.html) · [Verification](docs/chervil.md) · [Console checklist](docs/hardware-chervil.md)

The 287 targeted regressions and nine Chervil integration tests passed. The private trial bc550644 combines the Myules pub, party menu, automatic refusals, the night at the inn, the blue tent and ten more combat notices. From Rosemary the ledger rises from 457 to 470 Steam entries, 150 to 160 scripts with English and 87 to 91 of the 154 scripts on recorded opening routes. The five name substitutions in B2E do not count as prose. The eight voices of 18644 count as one source record. The 4 MiB Juniper Events ROM and IPS were rechecked separately against the Japanese Rev 1 image.

The approved refusal movies match at 134 frames for Robin and 101 for the Minstrel. Tatyana stays centered with a 39-frame hold in the combined replay. The inn question stays visible. [The cage gallery](work/chervil/show/index.html) separates Katarina’s controller approach after two temporary flags from seven speaker substitutions. The first possible press moves by five frames for Julian and two for Monika. All eight return to town together.

Tarragon and Coriander remain diagnostic controls. The [forest replay](work/tarragon/forest-diagnosis/index.html) isolated a reward dispatch timing change. Chervil guards the received item code and restores other drops at 61:E230. All eight forest routes agree with the earlier recordings, including the Quality and Supreme Balm cases. The checks cover 144 CPU snapshots, 360 exits, 13 victories and 27 save reloads. The formation recorder now ignores callbacks following its explicit end mark. Repeated Squall captures differ on 31 of 65 stills. Prior captures at each frame and 43 identical files corroborate the two runs. See the [test notes](docs/chervil.md) for details and reproduction.

## 2026-12-25 — Tarragon pub and inn trials

[Twelve-batch report](work/rosemary/progress.html) · [Pub](work/tarragon/pub/index.html) · [Party](work/tarragon-party/paired/index.html) · [Inn comparison](work/tarragon/cry/with-party/index.html) · [Test notes](docs/rosemary-cry.md)

The solo response and banter run on d621d2ee. Adding Tatyana’s party menu and centered refusal gives 3a8fa6b2. The two inn choices on that base produce ce10cf86 and 47cf25f3. The 32 targeted tests passed, including both orders of composition, both original inn trials and the paired member comparisons. The 65 ordinary visit files match Rosemary for every inn layout and base. The new story branches use assisted flags. All of these studies remain separate from the playable file.

The user chose the centered refusal and wide inn window. Their paired trial is 47cf25f3. The [same layouts on the ten extra battle notices](work/tarragon/myules/index.html) give 4ad0d2d4. The joined replay passed 20 party cases, 18 inn text checks and all 65 ordinary inn files. The [overall report](work/rosemary/progress.html) separates estimated effort from recorded coverage. The base replay for those notices and pub banter is e3fff252.

The [army victory study](work/oregano-menu/victory/paired/index.html) covers the default name. At the award checkpoint, injecting keyboard bytes for Luna or eight Ws gives Japanese glyphs in Rosemary and in the study. Keep the custom name work open.

## 2026-12-25 — Rosemary private trial

[Comparisons](work/rosemary/campaign/index.html) · [Tracker](work/story-map/rosemary/index.html) · [Details](docs/rosemary.md) · [Hardware](docs/hardware-rosemary.md)

Rosemary 49e1a595 passed the joined checks. The 214 targeted tests passed. Seven Rosemary integration tests and six pub tests passed on the follow-up run. The deliberate corruption test initially expected the wrong error description. It now requires the precise first bad frame. The 4 MiB Juniper Events pair also passed a fresh reconstruction.

The 48 additional speech markers preserve the script directory and move only the two speaking paths. The 24 gate comparisons cover all 16 role values. The 95 city runs contain 413 pictures. The tracker counts 457 distinct Steam entries across 150 scripts. Of 154 scripts reached on the eight routes, 87 contain some English. The new gate speeches were seen only with assisted flags.

Khalid’s campaign includes 6,712 changed graphics samples at the expected formation and command intervals. All 27 pictures from the separate victory comparison match the guarded reference. Monika’s two new battle titles account for exactly 68 changed video frames. Two Mesen captures on the same cartridge differ on 32 of 65 Squall stills. Every picture matches an earlier recording at the same numbered frame and the 43 binary, save and log files agree exactly.

The [next pub study](work/tarragon/pub/index.html) adds the solo response and banter on a separate image. Sarah takes 20 more frames to finish speaking. The earliest accepted A button moves from 20,109 to 20,129 with the same close latency. Both visits, the 12 single-button tests and all eight protagonist IDs passed. The second visit still has the original Japanese member list and refusal.

## 2026-12-25 — Rosemary army menu study

[Progress through Parsley](work/parsley/progress.html) · [Order gallery](work/rosemary/orders/index.html) · [Formation and victory checks](work/oregano-menu/formation/guarded/index.html)

The bc7adba8 study adds 39 menu labels to the first six. The original command IDs and text stay in place. The order lookup covers FD:5200–55FF so slot 48 can start at FD:5500. The display flag at $03ED separates the 16-pixel menu from 14-pixel strategy messages. Keeping the native message path prevents overlapping letters when learning slots 32 and 42. Their victory messages still need English.

The first menu matches Khalid’s ordinary replay. Each assisted group restores the same Snes9x state before tick 32550 and replaces only the six visible IDs at $7F:6F17. These tests check the rendered words, surrounding image and counts. They do not exercise the tactics. Compared with the guarded six commands and formation prompt, all 20 ordinary campaign pictures, 49,130 field samples and 19,700 full battle samples match. Run `python3 -B -m unittest tests.test_rosemary_orders` with the private recordings. The combined checks are recorded above.

## 2026-12-25 — Parsley private trial

[Eleven-batch progress](work/parsley/progress.html) · [Before and after](work/parsley/rescue/index.html) · [Story tracker](work/story-map/parsley/index.html) · [Checks](docs/parsley.md) · [Console checklist](docs/hardware-parsley.md)

Parsley 01f462ea adds nine Steam passages in 412 and the conditional 413 response. The 453 entries span 148 scripts. The recorded routes reach 85 scripts with English. The 413 flag cases remain assisted. Ten recordings cover 174 pictures, 312 visible lines and 35 five-pixel joins. The equipment returns at tick 11,822. A single test press six ticks earlier at B59 preserves the Myules contact. The last 11,410 work RAM samples on the inn walk match in full.

Sarah and Ellen have English Rapid Volley titles. Sarah also has the English mastery notice. Only 112 of 84,903 frame pairs differ and all changes fall in the expected panels. Nine further route and keyboard recordings agree on 369 captures. The three-core save matrix, 42 spells, 360 forest exits and both private Juniper Events files passed. Physical testing remains open.

The separate [Rosemary army trial](work/rosemary/army/index.html) covers six commands. Its 49,130 trace samples and 19,700 battle samples also passed with the first experimental gate edits. That gate design is excluded from the playable build because it changes later travel on other routes.

## 2026-12-25 — Oregano private trial

[Before and after](work/oregano/arrest/index.html) · [Ledger](work/story-map/oregano/index.html) · [Verification](docs/oregano.md) · [Console checklist](docs/hardware-oregano.md)

Oregano cbf3b207 passed 160 regression tests and eight integration tests. The 13 matched records in 40D include one standalone pause without words (62684) and one previously translated apology (62742), leaving 11 new text entries. The tracker total is 443 in 146 scripts. The old controller sequence delays confiscation by 89 ticks. The adjusted replay restores the original tick. Four storage comparisons include protected items and the stack limit. The standard Juniper Events ROM and IPS passed their separate recheck.

## 2026-12-25 — Oregano palace study

[The confrontation](work/oregano/palace/index.html) runs after Marjoram’s translated door scene on a separate cartridge. The nine controller recordings cover both choices, the previous input sequence, slower reading and three assisted name cases. Six English runs check 354 visible rows and 30 five-pixel gaps. The 13 Steam records include one already tracked apology and one pause without words. The [Myules continuation](work/oregano/palace/results.json) compares twelve later pictures and nine processor and sound samples. Recheck with `python3 -B -m tools.oregano_palace`.

[Khalid’s tavern study](work/marjoram-tavern/index.html#pace) includes 22 additional entries. The automatic version leaves the final complete line visible for 22 ticks. The manual version waits for the player on four pages. The confrontation is in Oregano. The tavern remains a separate study.

## 2026-12-25 — Marjoram private trial

[Nine-batch progress](work/marjoram/progress.html) · [Before and after](work/marjoram/second/index.html) · [Checks](docs/marjoram.md) · [Hardware](docs/hardware-marjoram.md)

Marjoram 9d2c6468 adds four Steam entries in 400. The six pauses fit after reflowing the last reply to 128 pixels. All four recordings reproduce the five-pixel gaps. Ellen’s Knee Split now preserves her departure timing. The existing Thomas and Khalid mastery recordings match across 172 files. The story ledger totals 432 entries in 146 scripts.

Continue leaves the inactive 400 pointer at 53C2E2. On all three cores, Marjoram at tick 1,450 matches Fennel at 1,449. The 188 changed logical pixels at the same tick fall inside four flames. The new reference applies only to the matching trial. The 95 town and palace runs cover 413 pictures. The later Myules walk matches after adjusting the controller inputs for the extra English pause. See [the combined measurements](work/marjoram/second/results.json).

## 2026-12-25 — Marjoram source check

[The chancellor at the door](work/marjoram/door/index.html) has four Steam records and five native pauses in 400. The [matcher](tools/marjoram_chancellor.py) verifies the extra initial line break in 62364 and the preceding speaker change on cartridge. The first 8,010 recorded event samples agree with Fennel. Two source checks passed. The four records remain outside the translated total.

## 2026-12-25 — Fennel private trial

[Eight-batch progress](work/fennel/progress.html) · [Before and after](work/fennel/fixed/index.html) · [Story tracker](work/story-map/fennel/index.html) · [Tests](docs/fennel.md) · [FXPak Pro checklist](docs/hardware-fennel.md)

Fennel e7474956 adds 16 Steam records in 842. The shared scene uses 16 screens and Katarina’s extra branch uses eight more. Ten runs check 780 visible rows, 75 five-pixel word gaps and all 328 markers. The tracker rises from 412 to 428 records and from 144 to 145 scripts. Eight opening routes now visit 83 scripts with some English out of 154 visited.

The B4A command reader covers ten titles in 13 placements. The first implementation skipped a narrow spell handler. The corrected reader preserves spell transfers and all 140,260 battle states. Twenty-four follow-up runs isolate the remaining subframe differences to the command code. The [spell verifier](tools/fennel_spells.py) checks all 28 shifted writes within their original blanking lines, the exact interrupt offsets and the timestamp changes.

Shadow Weave, Lightspeed and Blunt Strike use the Steam mastery template. Ellen’s Knee Split still uses the previous text and a transition can run one frame later. A separate trial restores both Ellen runs. After Monika’s bedroom dialogue, the eight-W test can avoid one encounter at the gate. A story-only control reproduced this with the original random routine. The Myules controller walk checks the unused palette queue tail for 25,299 samples. The expanded cartridge is separate from the refreshed 4 MiB Juniper Events ROM and IPS. The combined regression run passed 120 tests across Fennel, Dill, Sage and the shared spell checks. Physical testing is open.

## 2026-12-25 — Dill private trial

[Progress and comparisons](work/dill/aligned/index.html) · [Story tracker](work/story-map/dill/index.html) · [Emulator checks](docs/dill.md) · [FXPak Pro checklist](docs/hardware-dill.md)

Dill b617e791 adds 18 Steam records in 840, 844 and 845. The total rises to 412 entries in 144 scripts. The two new scripts with English coverage are Mikhail’s. The shared storm already had two translated entries. It now has twelve. The 16 source matches in 842 remain outside the count.

The storm uses a provisional wider dialogue box and keeps both native automatic waits. Edited names have five pixels of space after “that”. The first reader disturbed Thomas’s route and Monika’s eight-letter test. Timing the earlier name handlers separately restored the entire 137,415-frame Thomas recording and Monika’s party, clock and random cursor. The storm-only comparison also explains the 149 Funds brightness writes on adjacent vertical blanking lines. Mikhail’s extra page and longer opening add 330 frames on the ordinary input schedule.

The spell vendor passed eleven paired tests. Demilune, Alarm and Lightspeed cover thirteen callouts. All 121 spell recordings match Sage on their selected state and hardware evidence. Juniper Events was rebuilt separately with its IPS. Physical validation of Dill remains open.

## 2026-12-25 — Sage private trial

[Six-batch progress](work/sage/progress.html) · [Screenshots](work/sage/aligned/index.html) · [Story tracker](work/story-map/sage/index.html) · [Test notes](docs/sage.md) · [Console checklist](docs/hardware-sage.md)

Sage ab79bde1 completes the bedroom scene, adds two of Julian’s battle titles and translates the Warehouse headings and commands. The tracker rose from 389 to 394 Steam entries in 142 scripts. The guest walk and ten further cases cover edited names, the automatic introduction, a slower reader and two party branches. Short names keep the comma and the five-pixel gap after Lady.

The first punctuation change altered Sarah’s first fight. The next name lookup disturbed inn quotes. Both cases now have regression controls. Sarah as Luna matches all 35,870 samples. The eight-W run ends camp one frame earlier with the same ordered states and a two-tick play clock difference. Myules and Pidona match their earlier recordings. The 34 newly matched opening entries stay out of the translation count.

## 2026-12-25 — Thyme private trial

[Before and after](work/thyme/aligned/index.html) · [Story tracker](work/story-map/thyme/index.html) · [Measurements](work/thyme/aligned/results.json) · [Reproduction](docs/thyme.md) · [Console checklist](docs/hardware-thyme.md)

Thyme e0aae4a2 adds the kitchen exchange for Sarah and Thomas, both greetings in Castle Leonid’s guest wing, five battle positions and compact signed defense changes. Seven more Steam records bring the tracker to 389 in 142 scripts. Controller runs reached 80 scripts with English entries. The kitchen uses two additional manual confirmations, with 287 rows checked across seven name cases. The separate castle route reaches the partially translated bedroom conversation from power-on.

The first combined build changed forest movement after item use. Moving the battle title check above the low item fallback restored the original results across eight item recordings and 360 paired exits. Thomas’s replay retained 58 previous stills, all 13 victories and the 2,620-aurum finish. Three Julian pictures have small differences on one row of forest lighting. The 42 spells, seven Equipment cases, eight formations, 27 reloads and 24 companion imports passed.

All 50 Thyme tests and 71 earlier regression tests passed without skips. The [bedroom source check](tools/thyme_bedroom.py) matched five more records with one automatic wait and six manual pauses. Those lines still need English insertion.

Sign positions are provisional. The expanded cartridge awaits an FXPak Pro run. Juniper Events remains the verified 4 MiB ROM and IPS in build/latest-build.

## 2026-12-25 — Basil private trial

[Paired gallery](work/basil/synced/index.html) · [Story tracker](work/story-map/basil/index.html) · [Measurements](work/basil/synced/results.json) · [Reproduction](docs/basil.md) · [Hardware checklist](docs/hardware-basil.md)

Basil 7207fcf8 adds eight Steam text records in 4DF, 4E0 and B5E. The tracker now counts 382 records in 139 scripts. Controller replays reached 77 scripts with English across all eight openings. Visiting 4DF does not display its alternate line on the recorded route. Both new replies use assisted branches. The 14-page [assignment](docs/basil-sinon.md) has nine live substitutions. One original A pulse becomes two to read the final letter request. All 33 rows match for six names.

Earlier trials sent Thomas off the route in the snow or at Myules. Reordering the fallback and adjusting the cave hint and victory holds restored the 13 battle results, 1,000-aurum gift, boat, Pidona Jewel and inn return. All 41 existing screenshots match. The combined tests verified four more battle panels, 61 Events screens, all 80 spell lighting logs, 360 forest exits, 27 reloads and 24 companion imports. The [Feint comparison](work/basil-actions/feint.html) remains open. The former battle position retains its earlier left alignment.

Fifty focused tests and six combined checks passed. Juniper Events rebuilt byte for byte. Physical testing is still open. For the next batch the new [Thomas kitchen trace](work/kitchen-basil/thomas/field.tsv) shows seven pauses in 84B. [Luna](work/kitchen-basil/thomas/t6898.png) and [Julian](work/kitchen-basil/thomas/t7168.png) use different name paths. The [middle exchange](work/kitchen-basil/thomas/t7019.png) keeps two windows on screen.

## 2026-12-25 — Saffron A private trial

[Four-build progress and paired captures](work/saffron/timed/A/index.html) · [Story tracker](work/story-map/saffron-a/index.html) · [Verification](docs/saffron.md) · [Hardware checklist](docs/hardware-saffron.md)

Saffron A 20b79fbe brings the tracker to 374 Steam text records across 136 scripts, up 11 and four since Anise. Controller runs reach 152 scripts, including 75 with English. The new text covers the Castle Leonid entrance, audience, victory report and Pidona arrival. The party greeting uses an assisted case. Steam’s spelling “Velcome” stays in the review log.

Giving the victory name reader priority restored the Myules approach. Both entrance layouts completed the inn quest from power-on. A also passed the full combined suite with Spiderweb, Bite, compact unsigned Equipment values and the revised companion reader. Three pedestrian positions and later roaming vary. The test notes list the eight transient jewel memory differences. The gate indent and Bite remain provisional. Juniper Events rebuilt with identical ROM and patch hashes. Physical testing remains open.

## 2026-12-24 — Anise private trial

[Before and after](work/anise/field/index.html) · [Story tracker](work/story-map/anise/index.html) · [Checks](docs/anise.md) · [Hardware](docs/hardware-anise.md)

Anise 490cefee adds Steam 46082 and 58223. The tracker rose from 361 to 363 records and from 130 to 132 scripts with English. Of 152 scripts reached with controller inputs across eight openings, 71 now have English. The remaining 1,451 unique text matches need review. Thomas reaches 64 scripts. Two fresh runs with the same inputs matched player movement, party, balance and random state for 137,415 frames. Both completed the inn quest. Three pedestrians differed outside.

The [companion reader](docs/anise-menu.md) adds 25 entries. A narrower reader for legacy saves passed its isolated comparison. Test it on the next combined cartridge. [Battle recordings](docs/anise-combat.md) cover Goblin, Faye, Helldiver, Wrapper and Archanoid, plus [Peck and Lobo](docs/anise-peck.md). The Castle Leonid entrance, audience and victory report remain under test. The later report currently changes the approach through Myules. Juniper Events remains the standard 4 MiB pair.

## 2026-12-24 — Clove private trial

[Progress](work/clove/snow/index.html) · [Thomas reaches Pidona](work/thomas-pidona/complete/index.html) · [Checks](docs/clove.md) · [Hardware](docs/hardware-clove.md)

Clove 5fa6fbe6 completes the locked-door exchange with two Steam records and adds the shop digits and both forge messages. The tracker now counts 361 records in 130 scripts. Thomas’s controller recording grew from 21 scripts to 64. Across the eight openings the total rose from 131 distinct visits to 152, including 69 scripts with English. The route from power-on includes 13 victories, the jewel purchase, the free room and the return to the street.

The earlier Impale dispatch changed the forest fight. Four 47,001-frame runs isolated the first memory, random state and money differences. Clove restores the earlier Scratch path and the timing of Peck. The first 126,466 frames of Thomas’s field trace now agree with Cinnamon. All 125,830 spell brightness writes agree with Cinnamon too. The suite checked 17 door names, 60 shop fields, two forge states, nine save writes, 27 reloads and 360 paired field exits. The hardware ROM is staged separately. The standard Juniper Events ROM and IPS rebuilt to the same hashes.

The [five lower names](docs/clove-actions.md), [inn grammar](docs/snow-inn.md) and [castle gate](work/snow-leonid/gate.html) remain separate. Verify the following encounters when adding the audience.

## 2026-12-24 — Pidona door and progress review

[Five builds](work/nutmeg/progress.html) · [Seven pauses](work/pidona-door/muse/aligned/index.html) · [Shop](work/nutmeg-shop/index.html) · [Forge](work/nutmeg-labels/final/index.html) · [Evil Ogre](work/nutmeg-ogre/index.html)

Nutmeg remains the private trial. Since the Sequoia report the tracker added 12 records and nine scripts with English. The separate door study cc44f2b6 adds Steam 65586 and 65624 to the two existing English records in 531. The script moves to 53:4CC0 with an exclusive end at 53:4FE2. The old partial script stays in bank 44. The full row before Messina wraps automatically. The name reader draws the period with the last letters. Sarah uses a third tile in the frame other names spend skipping it. Across 17 paired runs all seven waits, the quest transition and the return of control matched Nutmeg. The default and typed versions of Sarah, Thomas and Katarina match down to the letter pixels. The blinking advance arrow keeps its original timing for each spelling method.

## 2026-12-24 — Nutmeg private trial

[Gallery](work/nutmeg/trial/index.html) · [Checks](docs/nutmeg.md) · [Quest](docs/pidona-rooms.md) · [Seven pauses at the door](work/pidona-door/search/index.html)

The 29177d3b cartridge includes ten new Steam records and brings the total to 359 records in 130 scripts. Unassisted controller runs reached 131 scripts and visited 63 containing English. In a separate test, supplying one prerequisite for Thomas let Katarina follow the clues, buy the jewel for 500 aurums and take the free room. The game retained 1,600 aurums and set B7 to three. The locked door at the top of the stairs then advanced the quest to four and restored control on map 000. Event 531 lives at 44:7698–786E. The two missing passages are Steam 65586 and 65624. The second reads party member zero through 39 00.

The three Settings routes retained all game state and 138 graphics snapshots. The two new action titles affected 68 of the 6,684 palace battle frames. Nine additional spell recordings isolated 36 brightness clock differences to the Impale branch. None moved to a different line. Two Mesen captures logged one callback after the stop. Independent repeats confirm both complete scheduled traces. See the [test results](work/nutmeg/trial/results.json) and [hardware checklist](docs/hardware-nutmeg.md).

## 2026-12-24 — Cinnamon private trial

[Before and after](work/cinnamon/fixed/preview.html) · [Tests](work/cinnamon/fixed/suite.json) · [Hardware](docs/hardware-cinnamon.md)

Staged the corrected e245e2ff image. Two new scripts raise the story tracker to 349 Steam records in 123 scripts. Controller routes reach 117 scripts, 60 with English. The tracker and selector check now retain the Cinnamon revision before loading earlier common events. All 3,072 selectors and both sets of glyph markers agree. The three Defend checks, six camp routes, palace battle, 42 spells and 360 item exit pairs passed. Two additional recordings reproduced the same final forest picture on both cartridges. Two more pairs matched at all 27 graphics snapshots. The standard Juniper Events ROM and IPS were rebuilt and verified.

The [special room and jewel purchase](work/pidona-clue/rooms/index.html), [Settings](work/cinnamon-menus/strict/index.html) and [two more attacks](work/cinnamon-actions/index.html) have independent captures. These are separate from the private cartridge.

## 2026-12-24 — Cinnamon study

[Combined comparison](work/cinnamon/fixed/index.html) · [Notes](docs/cinnamon.md) · [Pidona inn](work/pidona-inn/quest-check/index.html)

The post-Equipment heading read a 16-bit count of 6E02 instead of the byte 02. The corrected guard passes all ten Formation and Skills recordings. The two street dialogues match the earlier captures. The lower enemy label uses Steam’s spelling Caldawing. The complete battle and save suite on the corrected image remains open. Both [Scratch placements](work/sequoia-actions/placement.html) and [Ludwig layouts](work/pidona-district/ludwig.html) have separate captures. The [progress summary](work/sequoia/progress.html) keeps staged story counts separate from these studies.

The Pidona inn shares the regular menu with Myules. A separate quest menu adds “Make it free.” The assisted branch transfers control to an upstairs room and sets a quest flag. The ordinary stay returns to the counter. The site-specific Steam translations remain to insert.

## 2026-12-24 — Sequoia

[Combined comparison](work/sequoia/combined/index.html) · [Technical notes](docs/sequoia.md) · [Story tracker](work/story-map/sequoia/index.html) · [Two guests](work/myules-inn/party/index.html)

The new trial adds 16 Steam records across five scripts. It keeps the Pidona fare column, aligns the units at the inn and restores Skills labels after Equipment. The two-person Formation choices, Peck and Crossbolt are also in the combined image. The story tracker now covers 347 Steam records across 121 scripts. Power-on recordings reached 115 scripts and saw English in 58. Full Formation lists, Caldawing and two Pidona street conversations have independent comparisons.

The combined image reproduced 130,493 field samples for the inn and port. Two aurums restored Katarina’s WP from 1 to 26. Setting only current HP to 60 left HP and money unchanged in both languages. A test substituted 24 for the quote to distinguish guest count from cost. The approved B layout preserves both native numbers.

An additional inspection at frame 2,940 showed a Japanese [Formation heading](work/sequoia/combined/index.html#heading) after Equipment and Skills. The Skills control keeps Formation enabled on both sides. A second Mesen observer located all six help transfers per Spells route after a change to the dispatch address. The screen comes back on line 255 on Skills entry. An injected busy queue can prevent the upload, and the diagnostic retry stays out. The staged Sequoia ROM passed 12 boots, nine new saves, 27 loads, six name imports, 24 alias imports, three more writes and three restarts. Physical testing is pending.

## 2026-12-24 — Separate trials after Redwood

[Pidona](docs/pidona-port.md) preserves all 1,116 fare and punctuation pixels. The Steam greeting takes nine more frames. All eight destinations accept the original button presses. [Balance checks](docs/pidona-funds.md) cover each exact fare and one less. Only a paid trip to Ryblov makes Tatyana leave. The [inn](docs/inn-dialogue.md) uses Steam’s separate wallet and purse replies. The two numeric layouts passed six recordings each. The positions remain under review.

[Formation](docs/redwood-formation.md) starts on the Skills repair. The [forced busy transfer](work/redwood-queue/retry/index.html) puts the display restart close to the visible picture. Keep this diagnostic separate from the normal repair. [Peck and Crossbolt](work/redwood-actions/index.html) are also separate. None of these studies changes the staged Redwood file.

## 2026-12-24 — Redwood

[Combined gallery](work/redwood/trial/index.html) · [Verification](docs/redwood.md) · [Tracked text](work/story-map/redwood/index.html) · [Skills repair experiment](docs/redwood-skills.md)

Katarina now recruits Tatyana and sails from Myules to Pidona or Zweig. The third exchange adds 23 Steam records. The ferry and surrounding conversations add ten after excluding empty 57959. The resulting 331 records cover 116 scripts. The power-on recordings visited 101 scripts, including 54 with English. The two alternate tickets have assisted checks through Leave.

The [save comparison](docs/myules-saves.md) covers 18 writes and 96 restarts, plus three Redwood writes, three fresh starts and 24 imports. The saved ID survives Japanese, Juniper Events and Hemlock reads. Both bsnes cores needed more A presses on the steps. Repeating the same Accuracy recording can change the name before saving. The checks use the actual saved ID and coordinates.

Kick appeared 16 times in the forest and twice on Evil Ogre. [Fresh video and work RAM](docs/redwood-boss.md) isolated the palace differences to the action title, temporary rendering and stack data. All 360 item exits and the full spell timing trace agree with Hemlock. The [10-pixel cutoff](work/redwood/trial/spells/index.html) keeps 28 spell names in place and centers 14.

The private 8 MiB ROM is staged separately. The older Skills corruption still affects this trial. The separate repair reloads the labels on entry. The standard Juniper Events ROM and IPS were rebuilt with a byte-identical round trip. Only aligned Rowan has a physical cold restart report.

## 2026-12-24 — Tatyana after Hemlock

[Third contact on Hemlock](work/hemlock/third/index.html) · [All replies](work/myules-third/paired/index.html) · [Comparison code](tools/hemlock_third.py) · [Tests](tests/test_hemlock_third.py)

The separate `f66b76e6` image adds 23 Steam records and 18 scripts. All 17 replays, 51,006 field samples and 195 pictures match the earlier third-contact study. This includes the natural Katarina path and assisted actor and alias selections. The party gains Souffle during the controller run. The assisted Mikhail branch refuses recruitment. The comparison covers 329 new markers and both name fallbacks. Retest other readers and a saved party before combining these changes with a future hardware trial. The Hemlock ROM itself is unchanged.

## 2026-12-24 — Hemlock

[Private 8 MiB trial](docs/hemlock.md) · [Before and after](work/hemlock/balanced/index.html) · [Battle comparisons](work/hemlock/balanced/actions/index.html) · [Story coverage](work/story-map/hemlock/index.html)

Combined the three Myules studies with the third Faye attacker and both positions for Sylvan Dart. The balanced reader restores 40 complete work RAM snapshots across eight item setups. The two earlier mismatched stack bytes and the different lighting phase in an assisted Mesen screenshot are documented in [the action checks](docs/hemlock-actions.md). The final image passed 360 paired menu exits, all 42 spells, the palace and gate replays, 12 boots and 27 reloads. The new controller recordings include the two Myules routes. The tracker now covers 298 distinct Steam records across 92 scripts, with 48 English scripts reached.

The standard Juniper Events ROM and IPS were regenerated and the IPS round trip matched the 4 MiB preview. [Hardware testing](docs/hardware-hemlock.md) remains open for Hemlock. The third encounter, journal wording, signs and companion removal remain separate.

## 2026-12-24 — Myules studies after Dogwood

[Pub](docs/myules-pub.md) · [First contact](docs/myules-chase.md) · [Third attacker](docs/dogwood-faye.md) · [Active objectives](docs/dogwood-journal.md)

Katarina reaches the pub or takes the steps on controller input from power on. The pub clue has 12 additional text frames. Its first accepted tap is still three frames after the wait starts. The first Tatyana exchange uses four Steam records. Ellen and Katarina share Japanese text but have distinct English replies. All eight dispatches retain their pause frames after a one-frame correction. The pub and stairs edits compose in either order.

The [combined Myules trial](docs/myules.md) adds both street exchanges and the pub on a single cartridge. Replaying the pub and stairs covers 57 cases and 123 pictures, including the three-frame shift in Julian’s second reply. Mesen confirmed 2,023 bank 53 markers and 391 bank 55 markers.

The Faye study covers three battles and reveals Sylvan Dart on two of them. The journal comparison decodes all 36 objective records. The Steam log sometimes describes a completed task where the cartridge gives an active objective. Keep the two lists distinct during translation. Dogwood and the 4 MiB Juniper Events preview are unchanged by these studies.

## 2026-12-24 — Dogwood

[Private 8 MiB trial](docs/dogwood.md) · [Combined gallery](work/dogwood/gate/index.html) · [Full spell review](work/dogwood/gate/spells/index.html) · [Tracker](work/story-map/dogwood-gate/index.html)

Five further Steam records cover Mikhail’s question, Katarina’s refusal to answer, the order to leave and Katarina’s first return to Loanne. All four manual pauses and both timed pauses remain. The earliest successful gate press stays at frame 18,807. The expanded tracker contains 282 records across 79 scripts. The eight openings reached 40 scripts with English.

Conserve Strength, Wind Dart and Rapid Volley now appear in the tested action panels. Restoring draw time and covering the third enemy fixed the forest differences. Restoring 16 clocks on the unrelated action path also recovered the complete long Monika recording. All 360 pairs of forest exits now agree. The original failed [Balm and Celestial Dust comparisons](work/dogwood/joined/exits/index.html) stay available.

The cumulative log covers 1,725 distinct tests over multiple runs. The one test skipped while spell captures were incomplete passed on rerun. The standard ROM and patch remain Juniper Events. Additional Equipment signs, the companion branch and Faye’s third-position name are separate studies.

## 2026-12-24 — Chestnut

[Combined trial](docs/chestnut.md) · [Gallery](work/chestnut/restored/index.html) · [Coverage](work/story-map/chestnut-restored/index.html)

The verified 8 MiB cartridge brings the total to 277 Steam records across 75 scripts. The two last additions cover Monika’s objection and Katarina’s promise to recover the sword. Katarina now has a power-on recording through the palace. Events, profile digits and the two battle shortcuts passed on the same file. The three later actions stay separate after two versions changed battle outcomes.

The tracker now reads the script end as well as the instruction address. It counts 36 scripts with English in the eight recordings. Two apparent English visits were returns at adjacent addresses. All 41 tests in the focused rerun passed. The full nine-test Chestnut integration run includes the revised tracker, all spell margins and saves.

## 2026-12-24 — Juniper Events

[Standard ROM and IPS](docs/preview-juniper-events.md) · [Before and after](work/sycamore-events/juniper-full/index.html)

A skill font occupied the final twelve bytes of the Events conditions. Katarina could see an unrelated Maximus entry. Moving two dictionary columns restored all 123 bytes and preserved the 456 decoded records. The proper Maximus entry still appears when its condition is met.

The targeted rerun covered both journal routes, 539 skill and spell draws, 50,600 forest frames, 27 reloads and six name imports. All eleven preview and repair tests passed. Translation coverage is unchanged. The expanded Chestnut trial incorporates the same correction separately.

## 2026-12-24 — Chestnut studies

[The Masquerade](work/chestnut/exile/index.html) · [Confirmation panel](work/chestnut/profile/index.html) · [Shortcuts and canceling](work/chestnut/shortcuts/index.html) · [Checks by image](docs/chestnut.md)

The dialogue trial adds five Steam records across four events. The 275 tracked records exclude 72826 because it only pauses. Khalid’s full recording agrees. Three assisted callers and 18 edited Katarina checks reach the confession and preserve the Masquerade item lookup.

The first right-hand layout changed ten of thirteen Julian starting seeds. Keeping the original formatter and using two fixed transfers restores those seeds. The revised joined trial passed 34 steering pairs, 12 setup pairs and ten battle shortcut pairs. Three untranslated action panels follow Defend. The available expanded ROM is still Beech.

## 2026-12-24 — Beech

[Before and after](work/beech/center/index.html) · [Spell details](work/magnolia_slots/center/index.html) · [Checks](docs/beech.md) · [Story tracker](work/story-map/beech/index.html)

Fourteen spell announcements now have even margins within one pixel. The other 28 retain their earlier placement under the ten-pixel rule. The integrated cartridge passed 116 spell cases with 57 casts and five extra position tests. It includes compact setup ages and portrait HP and LP. The right-side profile remains a separate experiment.

Two shared farewell records bring the tracker to 270 records across 69 scripts. Twelve boots and 27 reloads passed. One later forest encounter fell outside the recording window, with first fight, inventory and return unchanged. Across 120 paired exits, 47 contacts came earlier, 59 later and 14 fell outside both windows.

The additional 25 tests passed, bringing cumulative recorded coverage to 1,618 distinct test names over multiple runs. Juniper remains the standard preview.

## 2026-12-24 — Catalpa

[Palace and wallet](work/catalpa/funds/index.html) · [Checks](docs/catalpa.md) · [Story tracker](work/story-map/catalpa/index.html)

The private expanded trial adds 11 Steam records and the compact Party balance. The 42 assisted name cases compare the windows against the original with each edit. Ellen and Sarah with eight W’s leave 17 frames before the next recorded press. All six camp keyboard recordings and all 27 save reloads passed.

The next battle trial will center only the 14 announcements whose margins differ by at least ten pixels. Both Sunshine examples keep their five-pixel difference. The three-pixel gap before the exclamation mark stays in place.

## 2026-12-24 — Magnolia

[Reading times and names](work/magnolia/bit16/index.html) · [All 42 spells](work/magnolia/bit16/live/index.html) · [Script tracker](work/story-map/magnolia/index.html) · [Rebuild](docs/magnolia.md)

The four approved reading times passed with Julian's default name and 17 assisted edits. The 257 tracked Steam records include the three new records through Julian’s reply. The subsequent [Katarina trial](docs/throne-katarina.md) found and fixed an out-of-bounds script jump on short names.

The first 42-spell combination changed the upper accumulator byte on six of eight item replays. The corrected version tests the pointer without loading it. Fresh recordings cover 116 spell cases, 57 casts, 988 item data files and 31 item panels. Two width measurements finish two master clocks later on the same scanline. The earlier partial recording of the menu suite lacked a digest. Rechecking after the three recordings finished passed all 43 new tests, bringing the cumulative total to 1,566 distinct passes across runs. A separate actor study found Japanese text outside Thomas’s first position, including Julian’s ordinary Sunshine command.

The private expanded trial stays separate from the standard 4 MiB Juniper ROM and IPS. No physical result is recorded for Magnolia.

## 2026-12-24 — Sycamore

[Gallery](work/sycamore/guard/index.html) · [Rebuild](docs/sycamore.md) · [Script index](work/story-map/sycamore/index.html) · [Clock and saves](docs/sycamore-saves.md)

Sycamore adds ten distinct Steam records after Khalid’s throne fight. The 254 records now tracked across 67 scripts include Thomas’s reply once. In recorded parts of the eight openings, the script cursor reached 68 scripts, 29 of which have tracked English.

The first two attempts at the palace punctuation code changed earlier name routes. Limiting the new code to bank 55 restored six keyboard replays. The revised menu selector also restored every later roaming sample in eight forest runs. The two-digit clock passed 27 reloads and six name imports. All 40 newly discovered tests passed, bringing the cumulative total to 1,523 across runs. A separate 37-test rerun covered Sycamore and five related modules.

The next combined trial uses the approved longer pauses for Khalid, Thomas and Julian. The physical report still covers aligned Rowan only.

## 2026-12-24 — Hawthorn and the opening tracker

[Before and after](work/hawthorn/actor/index.html) · [Notes](docs/hawthorn.md) · [Laurel story tracker](work/story-map/laurel/index.html) · [Hawthorn story tracker](work/story-map/hawthorn/index.html)

Verified 36 of 42 first-position spell commands and announcements, compact Skills and Spells selectors and the throne fight on one cartridge. The two requested spell bubbles have 40 pixels on both sides. The first two builds failed the campaign or combat memory comparisons. A check for Thomas before the width test restored the expected 6,684 frames and 85 transient byte differences.

The searchable script tracker joins distinct Steam message records to events and indexes sampled script addresses across eight openings. Juniper has 152 records, Elm 180, Laurel 241 and Hawthorn 244. A recorded visit never implies every branch was tested. The running suite reached 1,483 distinct passing tests across multiple runs including 43 new cases. Rechecked the standard Juniper ROM and IPS separately.

After Inventory, enemy contact varied. Of 128 matched exits, 51 were earlier and 62 later, seven agreed and eight pairs had no contact. The [second schedule](work/hawthorn/split-exits/results.json) varied both button presses across 240 pairs. The separate selector correction restored all eight original item runs. [Two-digit minutes](docs/laurel-clock.md), [six wider spells](docs/laurel-wide.md) and [the flush-left names](docs/throne-return.md) remain separate from Hawthorn.

## 2026-12-24 — Holly and Laurel

[Laurel comparisons](work/laurel/clean/index.html) · [Rebuild](docs/laurel.md) · [Holly](docs/holly.md) · [Monika](work/holly-monika/seven/index.html) · [Caldawing](docs/yew-caldawing.md) · [Ten spells](work/larch-magic/index.html)

Verified the four-stop forest branch and three-fight approach to Katarina. The default Monika now matches a typed Monika. The retained warning timing passes the full army comparison. Laurel includes 21 battle spell names in Thomas’s position. The 4 MiB Juniper ROM and IPS were rechecked separately.

The running record reached 1,440 distinct passing tests across successive runs. [List selectors](docs/larch-levels.md) and [the throne fight](docs/laurel-palace.md) passed independently. An earlier global cost hook changed the route. Restricting the hook to the secondary list transfer fixed that failure. Three intermediate memory values during the throne fight still need attribution.

## 2026-12-24 — Larch, forest thoughts and Loanne Palace

[Combined screenshots](work/larch/full/index.html) · [Rebuild and hardware notes](docs/larch.md) · [Forest script](docs/yew-rumors.md) · [Palace](docs/yew-loanne.md) · [Equipment and Inventory](docs/larch-menus.md) · [Six spells](docs/yew-magic.md)

The new branches preserve Steam's two versions of the forest thought. A missing delimiter in the first trial let the interpreter continue into unallocated bytes after the final line. The compiler now writes an explicit delimiter beyond each exclusive end. The army replay caught differences on the shared 850 path. Two empty native operations keep the original Khalid route in phase. Larch tests that return before comparing the full palace run, including 17 edited names.

The extra reading stops changed two of six camp schedules by 31 frames. The controller tests compare all events, party transitions, random cursor changes and all 64 five-pixel joins. The two ordinary openings still receive all 22 grants on time. The [recorded evidence](work/larch/full/results.json) distinguishes later enemy movement from the first battle outcome. The 128 related delays produced 62 earlier and 62 later contacts and four pairs with no contact.

The Larch cartridge uses 11 of the 42 English spell commands and announcements tested in Thomas’s position. The [next ten spells](work/larch-magic/index.html) and [Caldawing exchange](work/yew-caldawing/evidence/index.html) are separate. Keep the standard private Juniper ROM and IPS during hardware testing.

The running record reached 1,401 distinct passing tests across successive runs. Four Caldawing tests were rerun after their emulator evidence finished recording, followed by 53 other previously uncovered tests. The [additional timing study](work/larch/split/results.json) used 120 pairs per item with both menu presses varied.

## 2026-12-24 — Yew, English battle items and five spell commands

[Combined gallery](work/yew/index.html) · [Rebuild and hardware checks](docs/yew.md) · [Eight item panels](docs/ash-items.md) · [All exit schedules](work/ash-roam/index.html) · [Ellen’s transitions](work/yew/index.html#ellen)

The item renderer now skips redundant potion checks on two attack items. All eight first fights and returns match. Varying two menu presses showed different results from varying just the last press. Keep tracking Depetrifier across other starting states. The [optional Sitrep](docs/army-sitrep.md) remains separate because an early A press can affect soldiers in the next battle.

Yew adds the seven compact recipient attributes and three spells to the two-spell and eight-item trial. The six camp runs caught two brief differences for Ellen. The [new test](tests/test_yew.py) pins the exact clock, location and cursor changes. Video evidence covers 702 frames across the two transitions. The two-frame delay in starting a thought bubble leaves the advance unchanged. The other change occurs behind a black screen.

All 42 tests added since the previous coverage check passed, bringing the running record to 1,344 distinct tests at this point. This count combines successive runs. The Yew cartridge is a separate private playtest. The standard Juniper IPS still reproduces the standard ROM from Japanese v1.1.

## 2026-12-24 — Ash, Loanne and the party menu

[Before and after](work/ash/base/index.html) · [Build instructions](docs/ash.md) · [Assisted names](work/ash/base/camp/widths/index.html) · [Paired recovery](docs/item-target-join.md) · [Emulator checks](work/ash/base/results.json)

The approved five-pixel gaps now hold across all 64 assisted name comparisons. Moving the escort’s default name one pixel left kept the subsequent army battle identical. Shifting the following words disturbed it. The combined build reached Loanne with matching work RAM on 18,347 battle frames. The wider default lettering in two lines remains [under review](work/ash/base/lettering.html).

The compact party list reuses the final two blank name cells. An early version exposed numbers in the save preview. The corrected preview and nine save writes passed across three cores. In two-member item tests the menu opens one frame earlier than in Pine. Both Ash variants agree through recovery and return. Later roaming changed on three forest schedules. [First fights and inventory](docs/forest-outcome.md) still matched. The private trial is separate from the verified Juniper ROM and IPS.

## 2026-12-24 — Pine and Radom

[Army choices](work/pine/index.html) · [Return to camp](work/pine-radom/index.html) · [Reproduction](docs/pine.md) · [Spell command](docs/combat-art.md) · [MP tile](docs/combat-mp.md)

The [longer Cypress run](work/item-forest/index.html) found six changes in roaming movement and five different later encounters. A separate Japanese run changed the follow-up group after one extra frame before pressing B. Pine keeps the tested inventory updates and leaves the eight new combat item labels out. Both Pine and Pine with Radom reproduced the eight longer control routes exactly.

Khalid’s first orders and the report after victory now use nine Steam messages in the combined trial. Moving the army entry disturbed the battle. Switching to English after the victory kept the full battle memory unchanged. The [review log](docs/editorial.md) records a difference in who Radom blames. The separate combat study accounted for the five outstanding graphic IDs as four frames of glasses and a menu glove.

## 2026-12-24 — Cypress, inventory counts and map encounters

[Comparison gallery](work/cypress/fixed/index.html) · [Cypress test notes](docs/cypress.md) · [Quantities 1–99](work/stack-digits/index.html) · [Six departures](work/camp-original/index.html) · [Khalid’s orders](work/camp-radom/index.html)

The [inventory trial](docs/stack-digits.md) checks 571 amounts. Consolidating redundant map writes moved 14 Panacea uploads from line 0 to line 252 of the preceding frame. The [departure checks](docs/camp-original.md) covered the original maps with Luna and eight W’s, including Sarah’s moving reply. The separate army trial uses the exact Steam wording for the four orders and goblin report. Its controller runs reached the same formation and tactics screens with the same choice timings.

Cypress combines shop pages, field quantities and eight battle items. A change to the shared battle action code disturbed Khalid’s forest run. Routing only item actions to the extra renderer restored both ordinary forest replays. A new test that waits for enemies after victory exposed a further timing difference. Cypress remains a research build while this is investigated. No ROM or patch in latest-build changed.

## 2026-12-24 — Sinon routes, weapon mastery, battle items and shops

[Six heroes](work/tavern-84c/79940133/index.html) · [All weapon labels](work/weapon-skill-audit/paired/index.html) · [Item use](work/item-help-use/verified/index.html) · [Battle labels](work/item-potions/index.html) · [Shop transactions](work/shop-digits/paired/index.html) · [Catalogs](work/shop-digits/atlas/index.html)

The [Sinon trial](docs/tavern-84c-join.md) matched the dialogue-only build on 311,100 trace frames and 1,890 screenshots. Six protagonists each entered Sinon using the default name and four keyboard edits. The [mastery trial](docs/weapon-skill-audit.md) found 29 additional weapon labels beyond the nine distinct IDs visible with the opening flags. With the assisted mastery set, all 111 draws across 97 panels now match the expected English pixels.

The [item checks](docs/item-help-use.md) confirm that canceling preserves the item and using Skill Salts restores 25 SP. Balm restored 100 HP and Panacea restored 200 in combat. The field restriction is in the [editing log](docs/editorial.md). Three [battle item names](docs/item-potions.md) now use Steam wording in their original command and action boxes. The one-frame difference in Balm’s internal actor lookup left the visible transfer on the same frame.

The [compact number trial](docs/shop-digits.md) keeps the currency sign and digit positions at the right edge. A six-digit sale exposed a duplicated partial glyph. A second test found two uploads running into the next frame. Clearing the overlapping packet and delaying the price graphics to the existing second pass fixed both. The transaction tests cover 548 displayed numbers, including 31 quantities in order. The separate catalog test covers 298 listed prices across all 40 records.

## 2026-12-24 — Sinon and the inventory

[Compare the two headings](work/elm-banner/choices.html) · [Full item panels](work/elm-banner/index.html) · [Steam dialogue](work/tavern-84c/0cbff2ef/index.html) · [Combined checks](work/elm-banner/join/results.json)

The later Sinon trial restores all 47 dialogue groups and both new menu variants display the full 30 native item descriptions and all 15 weapon-skill rows seen in the test loadout. Six item descriptions need different line breaks. The first attempt to widen the inventory heading exposed a digit over the left edge. The [corrected layouts](docs/inventory-heading.md) preserve the original font. One reads Inventory using four cells. The other reads Items using three.

Both variants passed the extended bank sweep, the paired camp runs, the 2,001-frame menu exit and the three-core save matrix. The shared 84C and 84D changes leave the same 93 WRAM bytes different from Elm at each return sample. Full WRAM matches the new dialogue-only control after adding the menu changes. The assisted shop routes match the Japanese transactions for buying, cancellation, selling and insufficient funds. Both variants are private checks pending a heading preference. Juniper and the separate Elm console file retain their original hashes.

## 2026-12-24 — Elm hardware trial

[Elm playtest notes](docs/preview-elm.md) · [Camp and help gallery](work/elm-tests/index.html) · [Results](work/elm-tests/verified.json) · [Reproduction](docs/regression.md)

The private expanded cartridge now combines full Steam help for 145 entries with both keyboard repairs, the five-pixel join before default and custom names, and the centered soldiers’ response. Two controller runs cover the 21 shared camp screens, plus eight for Khalid. JulianA, Luna and eight W’s reached camp from the English keyboard. A longer pause on the forest walk avoids additional encounters on the first two routes. The recorded controller waits are test inputs only. The game still controls enemy movement.

The [inventory experiment](work/item-help/index.html) and [later Sinon replays](work/tavern-84c/0cbff2ef/index.html) are outside this image. The newer 84C selector fixes the earlier Khalid drift on the tested schedules. [Both camp routes](docs/tavern-84c.md) match through 22 supply grants. The alternate repeated-fight schedule retains a measured transient scratch word and three background pixel differences for Julian.

The [4 MiB Juniper pair](docs/preview-juniper.md) remains current. Reapplying its IPS to Japanese v1.1 reproduced the verified ROM. The previous FXPak Pro result applies only to aligned Rowan.

## 2026-12-24 — Expanded Sinon trial

[Compare inline and separate names](work/tavern-84c/placement.html) · [All tested name lengths](work/tavern-84c/index.html) · [Five-pixel spacing](docs/juniper-names.md)

The standalone 84C and 84D tests covered 30 pairs, including default and one-, two-, four- and eight-letter names. The [first combined forest test](work/creation-delete/arrival2.log) used 6a411b51. Under ordinary A pulses, Julian and Khalid reached B49 300 frames earlier. With ten advance pulses withheld at the final shared stop, both entered B49 and finished their first encounters on the control clock. In Khalid's later route the play timer diverged at frame 14,401 and the random cursor at 14,549. Keep these scripts out of the standard preview pending further investigation. These are trial observations on Snes9x, separate from the FXPak Pro report.

## 2026-12-24 — Juniper private preview

[Juniper](docs/preview-juniper.md) adds the keyboard and roster repairs, compact Equipment MP and the full Steam text for four tavern passages. The [comparison](work/juniper2/index.html) shows both ROMs. The 4 MiB cartridge still has 130 translated passages after the pilot. The original bank fits the full tavern script with six bytes remaining. Keeping the original reader avoids charging unrelated event lookups for the new messages.

The [verification record](work/juniper2/results.json) includes 53 dialogue routes, 1,773 markers, nine Mesen openings, 36 core runs, 27 slot reloads, six custom or legacy imports, 539 list draws and 256 MP values. The patch reproduces the tested ROM. [Regression instructions](docs/regression.md) separate the measured timing of the new dialogue from the matched forest checks.

The expanded [Elm trial](tools/elm_build.py) incorporates the centered group response, the five-pixel Guard gap, restored live punctuation and both keyboard fixes. The [two default routes](work/elm-keyboard/results.json) preserve 50 checked screenshots and three transfer tests. The [Skills and Spells trial](docs/help-atlas.md) is separate. A return from an extended menu visit changed an NPC and a subsequent encounter. The isolated correction restores the original hidden window height on dismissal. The repeat passed through the next field encounter. Keep the pager isolated while testing additional menu modes.

## 2026-12-24 — Rowan hardware and keyboard corrections

The first [physical report](docs/hardware-rowan.md) confirms Julian, Status, battle and a power-off reload on aligned 8 MiB Rowan with FXPak Pro. The original Japanese ROM removes one character per B. Rowan's first B revealed the surviving native bytes under an English default, and returning to a roster uploaded native graphics over the English labels. [The fixes](docs/creation-delete.md) materialize the English letters only on edit and restore the existing label transfer. Keep the original physical file separate from [the retest](work/rowan-hardware/RS3-Rowan-ExHiROM-Names.sfc).

[Both sizes](work/creation-delete/index.html) passed 152 keyboard observations each. Eight additional [re-entry routes](work/creation-empty/verified/index.html) passed 440 checks. Comparing aligned Rowan before and after the fixes gave identical captures and 50,600 matched state samples across Julian and Khalid with unedited names. The user chose the centered group cheer and five pixels after Guard for both edited and default names in the expanded trial.

## 2026-12-24 — Progress review and Steam restoration

The [illustrated review](work/progress-linden-rowan.html) separates the 11:03 Linden to 13:33 Rowan interval from subsequent experiments. It estimates about 30% overall, with a broad 25–35% range. The counts increased from 117 to 130 post-pilot passages and 49 to 53 routes. The verified test count grew from 837 to 1,040 at Rowan, then to 1,081 at the first review, 1,091 after the combined trial and 1,095 with the [Grand Slam checks](work/help-paging/native/index.html). The totals count each test once across successful runs. The 837-test Linden baseline is in [regression notes](docs/regression.md#linden-preview).

The [combined script](work/juniper-integrated/index.html) restores the 21 earlier differences together. The [council](docs/camp-council.md) supplies the last five. The image includes the 13 additional passages in 858, bringing the experimental count to 143 plus 22 pilot IDs. In Snes9x, Julian, Mikhail and Khalid reach the expected exits. The earlier tavern exit requires moving the recorded forest walk 60 frames earlier for Julian and Khalid. These are input changes in the test. Full checks of the subsequent battle outcomes and custom names are still open.

The [pilot](docs/pilot-steam.md), [supplies and Thomas](docs/camp-supplies.md), [Julian](docs/camp-julian.md) and [three other departures](docs/camp-literal.md) restore 16 earlier wording differences in independent trials. Thomas’s complete reply keeps four five-pixel word gaps on the Podorui row. The separate [forest comparison](docs/juniper-drop.md) explains the timing adjustment and the natural Faerie Stone receipt.

The [interface audit](docs/system-fidelity.md) covers 965 records. Among the 145 descriptions, 84 need more than two full rows. The player chose two seconds for automatic paging so the next page is easy to discover. Following the [temporary Mesen study](docs/help-paging.md), Grand Slam now alternates pages after 120 visible frames in a separate cartridge experiment. Input takes priority on the transition frame.

## 2026-12-24 — Juniper trials

The [Japanese relocation](work/juniper-bank/index.html) checks event 858 in an additional slot. The [English trial](work/camp-juniper/index.html) keeps the full Steam text for all 13 passages, including Mikhail’s thanks to Khalid. The [MP comparison](docs/digits-juniper.md) tests compact digits separately. Neither trial changes the private Rowan download.

## 2026-12-24 — Rowan preview

[Rowan](docs/preview-rowan.md) combines [three additional camp branches](docs/camp-rowan.md), 10-pixel Equipment WP, [crown labels](work/rowan4/crowns/index.html) and [victory payments](docs/wallet-english.md). The [gallery](work/rowan-preview.html) compares 34 pairs. The 130 post-pilot passages use 56 relocated events. The [script comparison](work/steam-fidelity/index.html) and [pilot comparison](work/pilot-fidelity/index.html) flag earlier differences. Use the Steam wording and reflow it by default going forward.

The [recovery](docs/rowan-recovery.md) moves English data out of compressed sprites, tables and battle graphics. A new [Wind Dart check](docs/wind-dart.md) distinguishes an artificial slot from a normal school grant. Repacking skill columns freed 776 bytes while preserving all 456 records. Earlier previews are comparison material only. The [regression checks](docs/regression.md) passed, including nine save writes and 27 reloads. Reapplying the IPS produced the tested 4 MiB image. [Physical checks](docs/hardware-rowan.md) are pending for that file and the separate [expansion](docs/rowan-expansion.md).

## 2026-12-24 — Hazel comparison

The [26 pairs](work/hazel-preview.html) include [Thomas at camp](docs/camp-hazel.md), [compact LP](docs/digits-hazel.md) and [profile checks](work/hazel-profiles.html). Hazel reached 124 post-pilot passages in 53 relocated events. The [event archive](docs/event-rebuild.md) reconstructs all 3,072 records. The [alignment study](docs/event-alignment.md) keeps possible matches separate. Hazel remains an unpublished control.

## 2026-12-24 — Alder preview

The [playtest](docs/preview-alder.md) finishes Julian’s 854 branch with three additional passages. [Monika’s reassurance](docs/camp-alder.md) keeps the live name and the original waits. The player accepted variations in reading time provided input and gameplay remain sound. One-frame probes show the same three-frame delay between reaching each pause and accepting a fresh press. Both planned single-press routes reach B3E together. Older holds can start too early and reach B3E 62 or 31 frames later.

The [40-pair gallery](work/alder-preview.html) includes compact [equipment HP](docs/digits-alder.md), [26 assisted skill awards](docs/gain-alder.md) and [Ellen’s natural Axe/Club gain](docs/gain-alder-natural.md). The centered labels leave margins within one pixel. Checking the native actor IDs corrected a caption mix-up among Ellen, Sarah and Thomas in the growth reports. The awards were already applied to the right party members. We regenerated the Spruce comparisons.

[Regression](docs/regression.md#alder-preview) includes a longer 722 recording that catches the eighth page after an earlier capture stopped mid-draw. The [expansion](docs/alder-expansion.md) and the 4 MiB cartridge match through that pause. The [Japanese archive](docs/event-rebuild.md) independently reconstructs all three event banks and preserves unresolved records. Text coverage remains 121 verified post-pilot passages. The script gaps have 2,483 bytes left and the separate graphics and code watch has 3,791 bytes left across fragmented space.

## 2026-12-24 — Spruce preview

The [private playtest](docs/preview-spruce.md) adds [Julian’s question](docs/camp-spruce.md), [Faye and Lobo](docs/enemy-spruce.md), [party stat gains](docs/gain-spruce.md) and [compact roster ages](docs/digits-spruce.md). The [gallery](work/spruce-preview.html) has fourteen pairs. The roster controls isolate digit spacing. The other pairs compare with Linden.

The first question reused a name mask with a four-pixel leading space. The review favored lining up all three rows. Reusing the greeting mask and removing its comma during the copy kept all three lines aligned. Both ordinary Julian routes matched the control timing. With an assisted eight-byte substitution the English text avoids a two-frame scroll and waits two frames earlier. Neither of the two extra single-frame A presses changed progression.

The first party MP renderer moved the next random draw and cost Thomas nine HP. Shortening the temporary native draw restored the roll. The first compact age renderer changed Julian’s opening seed. Retiming the roster copy restored the eight tested seeds. The first [expanded dispatcher](docs/spruce-expansion.md) hung on Japanese text immediately after Julian’s question. Testing the EF marker locally eliminated reentry.

The [source review](work/spruce-script.html) links all 118 post-pilot lines to the private Steam records. Twelve would have been missed by relying only on unique byte matches. The [hardware checklist](docs/hardware-spruce.md) separates the standard ROM from the experimental build. The [test notes](docs/regression.md#spruce-preview) cover controls, retries and release checks. The 4 MiB image retains 2,600 script bytes in six gaps. The separate storage watch found 4,389 bytes remaining in fragmented graphics and code space after the 689-byte allocation. Next work covers Julian’s reply, party skill gains and a variable high-resolution field.

## 2026-12-24 — Linden preview

The [Linden cartridge](docs/preview-linden.md) adds Mikhail’s advice about equipment, four action panels in the forest and eleven solo skill increases. The [gallery](work/linden-preview.html) pairs each scene with Aspen. The two Julian routes preserve the original wait and the following Monika lookup. Julian then enters event 854. The assisted room test stays in 853 for Thomas’s branch.

An early build brought Khalid back from Garuda 61 frames early. Separating the action sources into two ranges [restored the timing](docs/action-linden.md). The five formations now exercise both third turns. The [skill increase tests](docs/gain-linden.md) set up usage and initial levels, then check what the game actually awards. The [skill menu investigation](docs/skill-linden.md) traced the odd ジ4 to a missing category lookup in the forced list on the original game.

The [regression notes](docs/regression.md#linden-preview) cover the combined image. The [8 MiB experiment](docs/linden-expansion.md) now uses the entire translation, including the shifted supplies scene and live name reader. The private preview retains the 4 MiB layout.

## 2026-12-24 — Aspen preview

[Aspen](docs/preview-aspen.md) brings the Bold dialogue digits into the standard victory payment. Compare the [thirteen amounts](work/aspen-preview.html#payments) and the [solo HP message](work/aspen-preview.html#hp). The [camp reader](work/aspen-camp.html) jumps to all four revised Monika lines. The English default now has four to six clear pixels at the joins. The [edited-name comparison](work/camp-aspen-review.html#edited) also shows where the original comma still leaves a gap.

The first payment build passed the two assisted victories but delayed the return from Garuda by 239 frames. The renderer occupied a run of FF bytes beginning with a [live table terminator](docs/reward-aspen.md#battle-table-boundary). The final renderer leaves that region intact. The [regression checks](docs/regression.md#aspen-preview) also cover the last free inventory slot, full bags and stacks, and the two distinct third turns in five forest formations.

The [expansion study](docs/aspen-expansion.md) tests the three primary script pools and a nested name routine on Birch. The [private Aspen cartridge](build/latest-build/RS3-English-Aspen.sfc) stays at 4 MiB. See the [editing log](docs/editorial.md) for outstanding wording and display questions.

## 2026-12-24 — Birch preview

[Birch](docs/preview-birch.md) brings the five wider panels from the [Willow experiment](work/willow-widths.html) into the playable cartridge. The [gallery](work/birch-preview.html) shows all six turns, including both Ultrasonic Wave draws and the right-aligned Mirage Blade. The [camp reader](work/birch-camp.html) follows Mikhail’s conversation and the party’s departure over 31 screens.

The first implementation passed both assisted boss fights but changed Khalid’s forest route. [Filtering unrelated attacks early](docs/action-birch.md) restored that route. The new video tests compare 158 frame pairs. The [victory message tests](docs/reward-birch.md) exercise MP, Fish Scale and the singular aurum through display inputs. The original outcomes in both fights remain unchanged.

[Mikhail’s last warning](docs/camp-birch.md) moves the opening of event 852 into the existing overflow area. The 11 newly relocated draws use the original extension reader. A separate [8 MiB trial](docs/birch-expansion.md) moves two other pools containing 32 events. The [private build](build/latest-build/RS3-English-Birch.sfc) stays at 4 MiB. See the [regression instructions](docs/regression.md#birch-preview) for the release checks.

## 2026-12-23 — Willow preview

[Willow](docs/preview-willow.md) adds [Mikhail’s defense of Count Leonid](docs/camp-willow.md) above Monika’s answer. The [interactive gallery](work/willow-preview.html) compares both boss fights, WP increases, Dragon Scale and aurum awards. It shows the space needed for five remaining attacks using the approved Bold font.

The [attacker hook](docs/enemy-willow.md) originally advanced Khalid’s route early after battle. Reusing the source already in the CPU registers restored the full route. The [action checks](docs/action-willow.md) compare each changed panel with its staging buffer and check video memory on all three Gwayne turns. The [victory checks](docs/reward-willow.md) exercise five number widths without changing the payout.

The [8 MiB experiment](docs/willow-expansion.md) now matches the original arrest timing with all 16 events moved and direct lookup enabled. The [private preview](build/latest-build/RS3-English-Willow.sfc) stays at 4 MiB. See the [regression instructions](docs/regression.md#willow-preview) for the release checks.

## 2026-12-23 — Maple preview

[Maple](docs/preview-maple.md) brings typed high-resolution names into line with the default labels. The [name gallery](work/maple-names.html) shows JulianA, both keyboard colors, the eight-letter limit, confirmation, dialogue, battle and save slots. A narrow eight-letter name exposed a file-menu freeze. The palette update now publishes its first byte only once all colors are ready.

[Monika’s reply](docs/camp-maple.md) retains the live Brother lookup and the original pause. The [Doppelslasher bubble](docs/battle-maple.md) retains all seven announcement times and the native punctuation. Both assisted victories still match Japanese Rev 1 and Cedar.

The [separate indexed expansion](docs/maple-expansion.md) moved 8,037 bytes across 16 events and verified 430 markers. Direct lookup passed with two moved events but delayed confiscation in the larger trial. The [exported build](build/latest-build/RS3-English-Maple.sfc) stays at 4 MiB. [Tests and replay instructions](docs/regression.md#maple-preview) cover the verified release and both expansion trials.

## 2026-12-23 — Cedar preview

[Cedar](docs/preview-cedar.md) translates the eight keyboard defaults, separates adjacent M and W letters in high resolution and adds Mikhail’s reward with a live lookup of Loanne. [Compare the screens](work/cedar-preview.html) from name entry through a save and restart. Partial deletion still reveals the remaining Japanese characters.

Katarina’s [command panel](docs/battle-cedar.md) now fits Dragon Scale Blade and Doppelslasher. The [target panel](docs/target-cedar.md) shows Gwayne and Abyssal Naga. A wider attack announcement delayed the next action by one frame and changed damage, so the playable version retains the Japanese announcement. The [replay suite](docs/regression.md#cedar-preview) checks both battles against Grove and Japanese Rev 1.

## 2026-12-23 — Grove preview

[Grove](docs/preview-grove.md) translates the star and weapon pages, all eight default battle headers, Lobo and Faye in the target panel, and the rest of Mikhail’s reply on line 60876. The [gallery](work/grove-preview.html) includes the eight-W stress case and the older Miss, Stun and Blind graphics.

The [Punch regression](docs/battle-grove.md#punch-timing) showed why final HP alone is insufficient. Switching weapons redraws the actor’s name. Faster block copies restored the original intermediate damage across that encounter. The [replay](docs/regression.md#grove-preview) checks the action logs directly against Brook as well as comparing isolated features.

## 2026-12-23 — Brook preview

[Brook](docs/preview-brook.md) finishes the opening roster labels, translates Monika’s warning and Mikhail’s question and adds seven battle command labels and five announcements. The [gallery](work/brook-preview.html) can show a pair together or one larger screenshot at a time. See the [replay instructions](docs/regression.md#brook-preview).

The first age label showed only an r. Correcting the cell reference at C5:9C87 restored both letters. The battle command renderer preserves the native border tile on wide panels. Cross Slash needed an adjustment during temporary staging to keep its original return tick. Check the old attack announcements too, since the new renderer runs before them.

The [storage checks](tools/brook_storage.py) exclude script gaps and unused directory entries before allocating graphics. The recording follows the unmodified Vale cartridge through startup and event 4C0. Both the earlier positive controls and the uninstrumented replay must match.

## 2026-12-23 — Vale preview

[Vale](docs/preview-vale.md) adds eight protagonists’ names and occupations on the opening rosters, 49 names and 29 lines of help in Skills, and Monika’s introduction of her escort. Compare the [combined gallery](work/vale-preview.html) and the [emulator checks](docs/regression.md#vale-preview).

The wider memory watch revealed two startup reads inside graphics allocations used in Ridge. Vale restores all 2,509 bytes of the affected allocations and excludes them from the [shared graphics layout](docs/skill-strips.md#vale-layout). The original Ridge experiment remains available for comparison. Future menu work should use the audited Vale layout and compare all 378 earlier graphics fields.

On the camp route, the translated sentence moves the live Sinon lookup 19 frames later. Match the actual name expansion, pause and resume. The [camp fixture](tools/camp_vale.py) keeps its own environment variables separate from the existing Sinon tavern replay.

## 2026-12-23 — Ridge preview

[Ridge](docs/preview-ridge.md) adds nine lower labels on character confirmation, nine category headings, 35 weapon techniques with 49 lines of help and Mikhail’s warning before the escort request. See the [gallery](work/ridge-preview.html) and [verification steps](docs/regression.md#ridge-preview).

The first Ridge candidate failed the full screenshot comparison on line 48606 while its tile check passed. Four graphics had overwritten data in an FF run that the game reads during the scene. Moving the masks to EF:DCB5 and reserving FC:F279–F3FF fixed the affected replay. The new [read watch](tools/menu_watch.py) uses the first FF as a positive control. Keep comparisons outside text ink as well as checking the letters.

The [direct lookup](docs/event-direct.md) and [strip reader](docs/skill-strips.md) are independent trials. Test a combined build and record new controls before promoting either change.

## 2026-12-23 — Summit preview

[Summit](docs/preview-summit.md) adds the protagonist title, sex and defense labels on the confirmation page, 36 weapon technique names and 39 help lines, and the request to escort Monika north. Compare the [interactive gallery](work/summit-preview.html) and [test report](work/summit1/results.json). The character setup uses a separate timing count for each actor. Check the default startup seeds and the ABC battle together. The [new skill reader](docs/tech-more.md) extends the previous chain and must still reproduce all earlier weapon and spell pages.

The [8 MiB experiment](docs/event-bank.md) moves two complete events and checks the program counter on nested returns. In the first version a Japanese glyph could loop into the new dispatcher. A local bit test now sends an unmarked byte directly to the old renderer. Test both branches with the CPU sweep. Keep the [heading prototype](docs/tech-heading.md) separate from the verified build until the next batch.

## 2026-12-23 — Harbor preview

[Harbor](docs/preview-harbor.md) translates the eight default names on the last profile, adds [51 Skills names and 59 help lines](docs/tech-list.md) and extends the war camp through the [Podorui exchange](docs/camp-podorui.md). It keeps Relay’s proportional Bold dialogue and all 42 spell names and descriptions. Use the [interactive gallery](work/harbor-preview.html) to compare the profiles, wide custom name, weapon menus and camp timing.

[Profile timing](docs/creation-profile.md) depends on both the selected hero and whether the name was edited. Matching the eight default startup seeds alone missed a different enemy group after naming Julian ABC. The revised reader branches on the first byte before doing a default-name lookup. Retain the original ABC encounter checks as well as the eight startup samples. The reader and skill dispatcher both replace complete existing code spans, each with its own old digest and size check.

[Storage experiments](docs/harbor-storage.md) compare a decoder for 48 actual events with an expanded directory test. Keep the private ROM at 4 MiB pending execution of whole events from new banks and hardware testing. See [the test commands](docs/regression.md#harbor-preview).

## 2026-12-23 — Relay preview

[Relay](docs/preview-relay.md) adds a direct English title redraw during party switches, [all six spell schools](docs/spell-list.md), [the last creation question](docs/creation-labels.md) and [Monika’s greeting](docs/camp-advance.md). The [gallery](work/relay-preview.html) lets you step through each frame of the switch from Khalid to Monika. The [panel comparison](tools/panel_check.py) checks 102 frames and the handoff back to the field menu. Only the switch call at C5:3C76 changes for this fix.

The creation reader originally finished too soon for Khalid’s normal forest exit. Its delay loop restores the observed timing. Mesen must execute the 474-instruction confirmation trace at frame 727 before the existing storage checks. Mikhail’s standard opening now reaches the first eleven English blocks of the camp greeting. The static passage counter excludes this dynamic name, so a dedicated check validates his live actor bytes, the complete draw order, wait at 6,065 and return at 6,092.

The [capacity report](work/relay1/results.json) separates verified space within existing script pools from other unallocated ROM. Do not pool the 4,165 remaining bytes when planning a single event. The largest contiguous range is 1,536 bytes. There are 21 free event directory entries. The six-school spell change uses 16,748 bytes of edits, including code, graphics, directory and call sites. Future menu batches should measure reuse across rows and compare worst-case rendering time before choosing a compression scheme.

## 2026-12-23 — Atlas preview

[Atlas](docs/preview-atlas.md) combines the field-only [character details](docs/status-panel.md), [Squall](docs/spell-menu.md), the [escort request](docs/camp-continued.md) and location labels for party and save screens. The [location reader](asm/places.asm) shares tile patterns across names. The [controller test](tools/forest_save.py) saves and reloads Julian’s party in Sinon Woodlands. It compares SRAM and all seven screens with the original place reader.

The first attempt to update the shared status routine let the creation prompt overwrite the stats. A mode check fixed the profile screenshot but changed the forest encounter on Khalid’s longer Snes9x route. Frame 9,559 still showed B49. Moving both calls to the field menu restored event 84E at (712, 39). Run `python3 -B -m tools.camp_khalid build/latest-build/RS3-English-Atlas.sfc` to check that point quickly. The [complete replay](docs/regression.md#atlas-preview) continues to the camp.

## 2026-12-23 — Field preview

[Field](docs/preview-field.md) adds eight commands, three footer headings, 26 formation records, [equipment labels](docs/gear-labels.md), [Skills categories](docs/tech-categories.md) and [two camp passages](docs/camp-next.md). The [assembly](asm/field_menu.asm) selects the formation by its original offset. The six unmatched slots keep the original reader. The full [gallery](work/field-preview.html) includes all 32 formation numbers.

The keyboard reserves all of C5:2D00–2DFF, including runs of FF. The overlap check caught a provisional allocation inside it. The new code now lives outside that span. The common preload starts at C5:3411. Mode zero takes the equipment and category path. Other modes reach C5:341E through the original reader. The timing-sensitive read from [$75] keeps both tested default forest routes on course. The ABC custom-name test reaches combat later and checks two extra frames.

The seven free script ranges total 4,384 bytes. Use the per-range figures in the build report before allocating another script. The combined image remains 4 MiB.

## 2026-12-23 — Roster preview

[Roster](docs/preview-roster.md) combines the [party defaults](docs/party-names.md), [Khalid’s techniques](docs/technique-help.md), [Loanne speech](docs/camp-loanne.md) and [three-file save screens](work/roster-preview.html). The high-resolution menus share the actor-aware reader at C5:2A30. The save list supplies its own actor and name per file. The [builder](tools/roster.py) audits all changes against Rev 1 and checks that applying the exported IPS reproduces the cartridge.

Moving a slot-one record directly to another slot made the game show Empty. The multi-name test now writes each file in its intended slot and keeps its original offset. Event 8F2 moved to E1 to fit the Loanne speech. Only 13 bytes remain in the ED script pool. Plan another storage pass before a larger dialogue batch.

## 2026-12-23 — Names preview

[Names](docs/preview-names.md) integrates the keyboard with Commands. The profile affects the horizontal counter sampled at C0:01AA. The shorter default path keeps the tested forest encounters stable. The new dialogue dispatch checks WRAM before entering the proportional reader, so stock glyphs still run their original loop. The Save and Continue labels use the copy at 7E:43E8. [Controller captures](work/names-preview.html) include a cold boot through Julian’s first battle, Katarina’s real save and a Japanese custom save imported from Commands.

The [camp line](docs/camp-guard.md) adds a live Monika lookup and two frames before the input pause. The [battle tests](docs/battle-names.md) include the outline of the last W and [Tomahawk’s English call and help](docs/tomahawk.md). Earlier cartridges remain unchanged.

## 2026-12-23 — Proportional names and Commands

The [keyboard trial](docs/name-entry.md) uses the dialogue Bold widths for custom names. The eight-letter test name Abcdefgh spans 50 pixels including the outline. The invitation keeps the comma next to the name. The trial stays separate until more renderers, punctuation and existing saves have been checked.

The [Commands preview](docs/preview-commands.md) adds a war camp speech, item stats, four techniques and Hunting Bow to Menus. An early change to the player profile shifted the forest encounters. The final version leaves the shared profile call at C5:D5FA intact. The sweep caught a truncated Evade on nine items. Repacking the full word into two cells restored both uses. The original Tomahawk can rotate through scanline 182, so the checker includes that scanline and still requires the same 133 sprite pixels and hash.

## 2026-12-23 — Shop and battle menus

The [menus preview](docs/preview-menus.md) combines two shop-local glyph lists and [three battle weapons](docs/battle-weapons.md) with the expanded cartridge. In the [shop gallery](work/shop-prompts.html), canceling a quote preserves a zero-count stack on both cartridges. The first Longsword attempt shifted the next damage roll. Drawing that row directly restored the original completion tick and all nine Tomahawk checkpoints. The [English keyboard](docs/name-entry.md) remains separate. Its new name bytes survive an Snes9x save and restart, but unmodified renderers can show Japanese glyphs for those bytes.

The [woods and camp routes](work/field-dialogue-review.html) verify 11 visits to six translated lines from normal play. The menu and expanded builds match exactly on the recorded frames. Julian’s late press in event `854` differs from the four-event pilot and remains pinned in the comparison.

## 2026-12-23 — Expanded preview

The [expanded cartridge](docs/preview-expanded.md) combines BLIND, STUN and MISS with the 52 dialogue events and all 255 nonempty inventory labels. The [reviewed inventory](work/inventory-reviewed.html) includes Mystery Suit at 167. Five equipment names are resolved and nine phonetic IDs retain their placeholder meaning. Shop names use the equipment reader. The [battle panels](work/item-fields.html) need a separate solution for variable widths, especially Longsword.

[Feint evasion](work/popup-outcomes.html) uses a sidestep. Confusion and paralysis share star graphics in different palettes. The [battle GIFs](work/battle-gifs.html) show the three translated words. The [post-combat replays](work/post-combat-review.html) reach both replies with real victory results on Japanese Rev 1 and both previews. They use assisted entrances and a temporary combat loadout.

## 2026-12-23 — Combined preview and battle status checks

The [combined preview](docs/preview-plus.md) puts the 52 dialogue events, 241 names and moving MISS and STUN labels on a single cartridge. Start with [the screenshot comparison](work/preview-plus.html). The playable pilot and dialogue-only preview remain in their own folders.

The first inventory hook ran on every fixed-width cell. With that hook, Snes9x missed the frame 5192 transition and Mesen captured an unfinished final word on line 58455. Switching the call at `C5:D768` to handle a complete item at a time restored both checks. No reference frames or font spacing changed. The [inventory sweep](work/inventory-sweep.html) covers all 255 nonempty IDs. Fourteen displayable names keep their original Japanese pixels pending review.

The [map replays](docs/map-windows.md) show the four flagged passages and ten neighboring windows in full with supplied entrances and story flags. The [battle diagnostics](docs/popup-status.md) confirm ダーク from Eye Gouge and show the separate BLIND prototype. Id Break applied level-one confusion and displayed 49 damage. Both tested Miss flags selected the same artwork. The next checks include a genuine evasion, further status variants and the two post-combat replies.

## 2026-12-23 — Indexed dialogue preview and graphics trials

The [52-event preview](docs/compatibility.md) passes 49 paired dialogue routes, nine paired Mesen opening routes, 39 pairs on three libretro cores and 36 slot-one save sessions. An index reduced the worst case from six directory comparisons to four, restoring Snes9x’s tavern handoff on frame 5192. The [original-map gallery](work/compatibility.html) compares 19 lines on each core. The [rooftop](docs/original-map.md) uses an assisted entrance and post-battle result. Both languages follow the falling actor offscreen. The four-event pilot in `build/latest-build` remains unchanged.

Two separate prototypes display [12 item names in Bold](work/inventory-english.html) and [MISS and STUN in motion](work/popup-english.html). The battle trial shares an S between the two labels. The [battle checklist](docs/battle-graphics.md) tracks other status effects, damage digits and graphics. Evade, Blind and Confuse remain leads pending in-game identification.

## 2026-12-23 — 98 more passages on one trial cartridge

The [combined trial](docs/multibank.md) holds the four pilot scripts and 48 new scripts in a 4 MiB image. Mesen verified every event lookup and all 1,131 new English block markers. All 98 passages in 49 paired routes retained the Japanese first draw and close frames with recorded inputs. The [review page](work/multibank-review.html) highlights the 33 that reach their wait later. It includes 89 screenshot pairs. The playable build stays unchanged pending storage, pilot and save checks.

The [inventory check](docs/inventory.md) found 128 pixels for each name in all three tested fields. All 246 measured Bold candidates would fit. English storage and rendering remain open. The [battle trace](docs/popup-oam.md) found 31 frames per effect and a shared glyph tile. Review the [item screens](work/inventory-review.html) and [moving labels](work/popup-oam.html).

## 2026-12-23 — Dialogue returns, item widths and moving battle labels

The remaining [16 passages after script calls](docs/after-call-routes.md) closed on their Japanese frames with recorded inputs in two rounds of 19 Mesen replays. The [gallery](work/after-call-review.html) includes the full video memory text for the timed reply above the test camera. Two routes simulate the flag after combat. Correcting the argument count for `4F 08` recovered a window command in `5F4`. The 48 compiled event copies stayed byte-for-byte identical. The playable ROM and IPS are unchanged.

The [item audit](docs/item-fit.md) measured 246 names in Bold and held ten for review. Of those measured, 210 exceed the original eight-byte slots at one byte per character. Screen widths still need checking. The [battle audit](docs/popup-audit.md) tracked how Miss and Stun share one tile and move in pieces across 37 recordings. See the [original frames](work/popup-audit.html).

## 2026-12-23 — Longer English dialogue

All 29 passages previously blocked by drawing time now compile in [21 temporary event copies](docs/batch.md#longer-dialogue). The batch rises from 69 to 98 replacements outside the pilot, across 48 events. The full Steam wording and original Bold spacing fit. The 26 button prompts keep their input pauses. The three timed windows spend part of the wait drawing text so the script resumes on cue.

The [paired gallery](work/longer-review.html) shows isolated screens and event captures. All 29 close on their Japanese frames with the recorded inputs. Five windows cross the screen edge in the test location in both languages. Check those on their original maps and review the reading time for the timed lines. The playable build and IPS are unchanged. The bank choice belongs to a separate menu experiment.

## 2026-12-23 — All 182 sampled events decoded

The [bank and timed ending](docs/batch.md#bank-and-ending) bring the window sample to 547 of 547 modeled passages. Of those, 443 have a consistent window size and slot. The 40 previous event copies containing 69 automatic replacements outside the pilot remain byte-identical.

The [gallery](work/bank-review.html) shows the bank prompt and both selections. The ending is under a spoiler toggle. Two temporary cartridges use the short answer “Yes.” and an adapted 12-row ending with a live Japanese name. The tests compare six wallet cases and both name lengths with Japanese Rev 1. These wording choices still need review. The playable ROM and IPS are unchanged.

## 2026-12-23 — The arrest and a changing name

[Three more events](docs/batch.md#the-arrest-and-a-changing-name) bring the sample to 180 of 182 events and 541 of 547 passages modeled. The compiler proposes 69 passages in 40 event copies outside the pilot. All 39 previous copies are unchanged. A newly recognized path into `B59` makes one previously held passage ambiguous.

The [gallery](work/extended-review.html) shows the arrest reply and two lines tested separately in shared windows. Mesen checks item storage, protected gear, a four-byte addition and three ways to supply a name. The temporary trials leave the playable ROM and IPS unchanged.

## 2026-12-23 — A deal with the Tornado

The [three scenes](docs/batch.md#the-tornado) account for ten more modeled passages. The decoder now covers 177 of 182 sampled events, with 429 resolved passage sizes. Two replies bring the total outside the pilot to 68 compiled passages in 39 event copies. The 38 earlier copies are unchanged.

The [gallery](work/tornado-review.html) compares the replies in the temporary English cartridge with Japanese. Both languages reach the same supply scene or alternate story branch at the same time. Separate Japanese runs check open and closed cursor resets, a full bag and two capped stacks. One of those stacks exposes a closed-window path in `859`, so the compiler now flags line 61700 for that reason. The playable ROM and IPS remain unchanged.

## 2026-12-22 — Battle and training choices

The [six choice events](docs/batch.md#dialogue-choices) account for 14 sampled passages. The decoder now models 174 of 182 events and resolves 420 passage sizes. All 38 earlier copies with 66 English passages outside the pilot remain byte-identical.

The [gallery](work/menu-review.html) compares every battle and training choice on temporary cartridges. In 26 Mesen sessions we checked all eight English selections against the Japanese originals and followed ten other Japanese paths. The room tests cover menu behavior through selection. Full battles and training sessions remain open. The playable ROM and IPS are unchanged.

## 2026-12-22 — The Eraticator and party equipment

The [item checks](docs/batch.md#items-and-equipment) resolve four events containing 12 sampled passages. The compiler now models 168 of 182 events, resolves 408 passage sizes and proposes 66 English replacements in 38 events outside the pilot. The 37 previous copies remain byte-identical.

The [gallery](work/party-review.html) shows Steam line 82273 in a temporary cartridge. Mesen verifies the same Eraticator reward in Japanese and English, including the early return when the player already has one. Separate runs check the Everfrost Crystal, equipment transfers and storage capacity. The playable ROM and IPS remain unchanged.

## 2026-12-22 — Voices in the dark

The [rescue scene](docs/batch.md#voices-in-the-dark) added five compiled passages across two events, including the first trial in a 7 × 1 window. The [gallery](work/rescue-review.html) compares all five with Japanese. Both routes reach the next event on the original frame. Four more Mesen runs check single-byte, two-byte and empty values for the indirect glyph reader.

The decoder now models 164 of 182 events. It resolves 400 passage sizes and proposes 65 replacements in 37 events outside the pilot. All 35 earlier copies are unchanged. The playable pilot and IPS remain unchanged.

## 2026-12-22 — English after a nested call

The [address-based renderer](docs/batch.md#english-after-a-call) lets the compiler prepare 19 more passages across 12 events. The total outside the pilot is now 60 passages in 35 events. All 23 earlier copies remain byte-identical. The playable ROM and IPS are unchanged.

Eight Mesen sessions compared both Grail paths, a conversation about Robin and the Masquerade speech with two live names. The [gallery](work/return-review.html) includes the full Robin text from video memory because the borrowed room cuts off the lower window in both languages. The other 16 new passages still need runtime checks.

## 2026-12-22 — Expanded Bold and the Masquerade

The [expanded alphabet](docs/batch.md#expanded-bold) covers all 547 sampled passages. The compiler now proposes 41 replacements across 23 events outside the pilot. All 159 aligned company names fit the 128-pixel field at the selected spacing. The [gallery](work/alphabet-review.html) shows the Mesen captures and a searchable menu preview.

The timed Masquerade speech reaches the same wait and return frames as the Japanese version. Four temporary Mesen sessions and the existing castle, linked and branch suites passed. The playable pilot and IPS remain unchanged.

## 2026-12-22 — Inline branches and a higher offer

The [branch decoder](docs/batch.md#inline-branches) now handles all 44 events previously blocked by inline destinations. The sample reaches 161 of 182 events, 383 resolved passage sizes and 28 proposed English replacements in 18 events outside the pilot.

The [gallery](work/branch-review.html) shows the temporary English counteroffer, both Japanese menu selections and the two pronouns printed inside a sentence. The six Mesen checks verify the event transfers and the amounts passed to the next script. Only the trial cartridge adds Bold digits 0 and 2. The four-event playable build and IPS remain unchanged.

## 2026-12-22 — Calls, inherited windows and two English speeches

The [linked event checks](docs/batch.md#linked-events) followed both branches of a nested conversation and a normal handoff through three events. The [gallery](work/linked-review.html) shows the crew’s question and reply on temporary cartridges in Katarina’s room. The English and Japanese scripts returned control on frame 8157. The playable pilot and IPS are unchanged.

The window analysis now models 94 of 182 candidate events and resolves 222 passage sizes. It proposes 25 replacements in 15 events outside the pilot. The renderer still needs a reliable way to recognize text after a return. The game restores the script pointer and leaves the event ID set to the last selected event.

## 2026-12-22 — Window detection and the first compiled batch

The [window analysis](docs/batch.md#using-the-sfc-window-table) resolved 130 passages and generated 13 proposed English replacements in nine events outside the pilot. The [gallery](work/window-review.html) shows the temporary castle trial on Katarina’s and Monika’s routes. All 251 unit tests, ten Japanese observation sessions and two English trial sessions passed. Both versions entered event `841` at frame 3474. The published ROM and IPS hashes are unchanged.

## 2026-12-22 — The complete Sinon conversation

The [playable build](docs/playtest.md) now includes all of event `84A`. The [gallery](work/tavern-end.html) shows the last five pauses, both Julian names and the scroll between windows. The [suite](docs/tavern-end.md) passed 45 paired cases with 334 screen comparisons, six additional core sessions, 36 save sessions and two full selector sweeps. All 242 unit tests passed. The IPS reproduces the tested ROM exactly.

The [batch study](docs/batch.md) checked 547 candidates in 182 events. Outside the four pilot events, 247 fit a hypothetical 9 × 3 window and 265 fit 14 × 4. The actual window and control flow still need verification. The study leaves the playable ROM unchanged.

## 2026-12-22 — A ship from Yarmouth

The [playable pilot](docs/playtest.md) now includes Julian’s news and both pages of Ellen’s first reply. The [gallery](work/ship.html) shows the Steam wording, both name paths and the scroll into Japanese. The two place lookups move six and four frames later to follow English word order. All three pauses retain their original timing. Adding O to Bold brings the number of measurable company names to 58. All 58 fit.

The [ship suite](docs/ship.md) passed 44 paired checks with 319 screen comparisons, six additional core runs, 36 save sessions and two 3,072-ID sweeps. All 232 unit tests passed. The IPS reproduces the tested image byte for byte.

## 2026-12-22 — Thomas asks Sarah for help

The [playable pilot](docs/playtest.md) now covers the shared Sinon tavern dialogue through the kitchen request. We shortened the Steam wording to fit the original 144-pixel rows in Bold. The [screenshots](work/kitchen.html) show Sarah’s default and eight-character names, the scroll, the moving window and the two Japanese continuations. The first pass scrolled twice after a full row. A one-frame skip keeps the question visible and restores the original timing.

The [kitchen suite](docs/kitchen.md) passed 44 paired checks with 319 screen comparisons, six additional core runs, 36 save sessions and two 3,072-ID sweeps. All 224 unit tests passed. The IPS reproduced the tested ROM byte for byte.

## 2026-12-22 — Julian and Thomas in the tavern

The [playable pilot](docs/playtest.md) now includes Julian’s request and Thomas’s answer. The [gallery](work/exchange.html) shows the nickname, default names and both eight-character names. An extra transparent draw scrolled the first line away with a full-length Ellen name. Skipping that draw with a one-frame instruction preserves the text and pause timing. Bold gained B and E. All 57 measurable company names fit their fields.

The [exchange suite](docs/exchange.md) passed 43 paired checks with 304 screen comparisons, six more core sessions, 36 save sessions and two 3,072-ID sweeps. All 217 unit tests passed. Applying the IPS to Japanese Rev 1 reproduced the tested image byte for byte.

## 2026-12-22 — English arrival in Sinon

The [playable pilot](docs/playtest.md) now includes the innkeeper’s greeting and Julian’s weather report from the Steam script. Both fit their original windows with Bold and require the same input as the original. The [comparison](work/arrival.html) also shows the next request, which still uses Japanese. The two new capitals allow 48 of 159 aligned company names to be measured. All 48 fit their fields.

The [arrival suite](docs/arrival.md) passed 41 paired replays, six fresh tavern references, six additional core sessions, 36 save sessions and two 3,072-ID sweeps. All 210 unit tests passed. The verified IPS recreates the tested four-event ROM.

## 2026-12-22 — The full Sinon tavern map

The [event reader](tools/sinon.py) reassembles `84A` from 94 instructions. The 567-byte round trip adds 449 distinct bytes to the Japanese reconstruction. The [map](docs/tavern.md) records the two name paths, three place commands, movement between text fragments and both exits. Steam’s English omits Loanne and Julian’s name in the last two speeches and changes one pause count.

All 203 unit tests passed. The six paired Mesen replays covered every instruction and 148 in-event captures across Japanese Rev 1 and the three-event pilot. The [gallery](work/sinon.html) shows the Japanese screens with English captions. The pilot and IPS are unchanged.

## 2026-12-22 — Monika’s ride

The [three-event build](docs/ride.md) adds event `849` to the integrated selector and relocated Bold font. The 38 glyphs include Y and v. The English window closes at the original frame on every tested route. The [comparison](work/monika-ride.html) shows the Japanese and English captures. The next scene in the tavern is still Japanese.

All 198 unit tests passed. The new suite used the earlier passing Bold run as its reference. It passed 41 paired replays, six additional core sessions, nine saves, 27 restarts and two 3,072-ID CPU sweeps. The six English windows accounted for 468 observed glyph reads. All four emulators matched the reviewed window after color conversion. An independent read of the 12 IPS records reproduced the tested 4 MiB image. The [playtest guide](docs/playtest.md) lists both hashes.

## 2026-12-22 — Bold in the playable pilot

Joey selected D · Bold at its original width for both dialogue and high-resolution menus. The [playable SFC and IPS](docs/playtest.md) use it for all nine opening pages, Sarah’s default name and Katarina’s prompt and choices. The [gallery](work/screenshots.html) opens on this build. The original combined image remains the regression reference for the selector and storage experiments.

The [business width check](docs/business.md#english-spacing) covers 27 of 159 matched names with the current alphabet. All fit the 128-pixel fields. Name entry and business screens still use Japanese. The [high-resolution samples](work/high-res-font.html) were temporary Mesen previews.

The [Bold regression run](docs/regression.md#playable-bold-font) passed 193 unit tests, 304 emulator sessions and 1,871 visual comparisons. The Bold subset covered 39 paired runs, 3,546 glyph reads, three saves and 27 restarts. An independent read of all ten IPS records reproduced the tested SFC from Japanese Rev 1. All 302 gallery images decoded and the 52-image font review passed navigation and zoom checks at 500 and 1,280 pixels.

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
