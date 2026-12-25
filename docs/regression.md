# Regression testing

## Dill · Storm, spell shops and Loanne

[Verification](dill.md) · [Integrated checks](../tools/dill_checks.py) · [Staging tests](../tests/test_dill.py) · [Storm](../tests/test_dill_storm.py) · [Mikhail](../tests/test_dill_mikhail.py) · [Vendor](../tests/test_dill_menu.py) · [Actions](../tests/test_dill_actions.py) · [Spells](../tests/test_dill_spells.py)

Run `python3 -B -m unittest tests/test_dill*.py tests/test_sage*.py` with the retained private recordings. Verify Thomas’s complete route and the two Monika names after any change to the return guards. Check the earlier Funds and isolated storm brightness logs, the 306 visible storm rows and all 22 later Mikhail pictures. A parent folder named `wide` activates assisted data in some Mesen scripts. Keep ordinary tests under `aligned`.

## Sage · Castle Leonid, Julian and the Warehouse

[Verification](sage.md) · [Combined tests](../tests/test_sage.py) · [Source guards](../tests/test_sage_bedroom.py) · [Names](../tests/test_sage_guest.py) · [Battle](../tests/test_sage_actions.py) · [Warehouse](../tests/test_sage_menu.py)

Check ten guest pages in 11 runs. Require the 132-frame introduction and the five-pixel gap before Monika. Keep the rejected Sarah and Myules recordings to show that the tests detect both regressions. Verify the exact wide-name transition sequence and clock deltas. Check the two 34-frame titles, six Warehouse cases, 80 lighting logs and both complete Squall cursor pictures against the control cartridge.

## Thyme · Kitchen, castle and battle timing

[Combined evidence](thyme.md) · [Build and tracker](../tests/test_thyme.py) · [Source and name guards](../tests/test_thyme_kitchen.py) · [Timing](thyme-aligned.md)

Match 58 prior images, all 13 victory frames and every transaction to Basil. Restrict the new controller presses to the kitchen. Check both lead names, punctuation, every page and the return to 84C. Verify guest greetings from power-on and four assisted branches. Recheck the eight forest items and compare all 360 exits individually. Inspect the three lighting frames, the 74 horizontal clock differences during vertical blank, all seven Equipment pairs and the save matrix before staging.

## Basil · Sinon, the count and the Events journal

[Combined evidence](basil.md) · [Castle controls](../tests/test_basil_castle.py) · [Build and tracker](../tests/test_basil.py)

Check 137,415 controller frames from power-on and allow only the recorded change to the final letter request. Match all 41 earlier screenshots, 24 party samples, 13 victories, all money changes, the jewel purchase and the end of event 531. Recheck six names, four branches in the throne room, 360 forest exits, 80 spell lighting files and all four battle positions. Keep the Events row check separate from the journal translation. Check every local report link before handoff. Physical testing is open.

## Saffron A · combined cartridge

[Measurements and reproduction](saffron.md) · [Tests](../tests/test_saffron.py) · [Comparison](../work/saffron/timed/A/index.html)

Rebuild both entrance layouts and their controls. Check the complete controller trace, 13 victory times, revised companion restarts, 3,072 pointers and four new event records in the story tracker. Exclude pause-only rows 45655 and 45708. Check all local gallery links. Reject a different image, incomplete imports or changed forest exit counts. Retain the isolated Equipment comparisons on the four jewel cases and eight forest runs. Only A has the full suite. The [hardware checklist](hardware-saffron.md) remains open.

## Anise · Castle Leonid to Pidona

[Evidence](anise.md) · [Combined tests](../tests/test_anise.py) · [Comparisons](../work/anise/field/index.html)

Rebuild four cartridges. Check each new script against the Japanese source and Steam wording, reserved bytes, marks, event table and five rendered pages. Match the full power-on input recording, 13 victory frames, 24 memory samples per side and the return to Pidona. Check six spell controls, the repeated single-member Formation recording, 35 companion slots, menu and battle overlays, 360 forest exits, nine save writes and 27 reloads. Reject mismatched build or evidence before staging. Keep the 379 transient memory differences on the legacy restart and three pedestrian regions in the final screenshot visible in the report. Physical testing is open.

## Clove · Thomas, battle timing and shops

[Evidence](clove.md) · [Controller route](thomas-pidona.md) · [Checks](../tests/test_clove.py) · [Report](../work/clove/snow/index.html)

Run `python3 -B -m tools.clove_preview --stage` against the private captures. Check that the original divergent forest replay still fails at the three known frames. The corrected Thomas route must agree with Cinnamon before frame 126,466, win 13 fights, spend 500 aurums and leave the inn with the same party and one jewel. The full input sequence, 20 memory comparisons and 71 screenshot comparisons protect against a changed outcome after that point.

Run `python3 -B -m unittest tests.test_clove tests.test_thomas_pidona tests.test_clove_forge tests.test_pidona_muse`. These cover the timing repair, the recorded light traces, combined controls, script ranges, 17 door names, shop graphics, forge prompts and staging failures. Keep the [enemy labels](clove-actions.md) and [solo grammar](snow-inn.md) as separate experiments.

## Pidona door · separate from Nutmeg

[Gallery](../work/pidona-door/muse/aligned/index.html) · [Test cases](../tests/test_pidona_muse.py) · [Reader](../asm/pidona_door.asm)

Run `python3 -B -m unittest tests.test_pidona_muse`. The checkpoint comes from the assisted inn quest. The unedited run, eight default names and eight typed names give 42,840 paired frames. Each pair checks the seven wait intervals, all foreground text pixels in seven captures, the wallet, quest byte, movement, random state, game data digest, inputs and the exit screens. The three shared spellings also check the blinking arrow against each respective control. The dispatch probes compare all 3,072 slots and 229,379 samples. Full protagonist playthroughs and physical hardware remain separate tests.

## Nutmeg · paired overlays, live prices and controller coverage

[Verification](nutmeg.md) · [Trial tests](../tests/test_nutmeg.py) · [Inn tests](../tests/test_pidona_rooms.py)

Run `python3 -B -m tools.nutmeg_preview --stage` to verify the captured trial before refreshing the private file. Each of the four changes has an independent control. Keep the guest count and price distinct in a display test. Compare the shared offer, all quest choices, a short balance, B, the two WP treatments and the upstairs quest progression. Do not count assisted traces as unassisted story visits. Confirm all three new spell timing traces against both versions and Headbutt alone. The two post-stop tests require fresh matching traces, complete SRAM and video evidence and the precise recorded suffixes.

## Cinnamon · Formation heading, street and battle

[Trial notes](cinnamon.md) · [Tests](../tests/test_cinnamon_suite.py) · [Gallery](../work/cinnamon/fixed/preview.html)

Run `python3 -B -m tools.cinnamon_suite verify` against the saved captures. Check the original Sequoia counts separately. Cinnamon adds two street scripts and 37 text markers. Hold the heading after Equipment and Skills through frames 2940, 3120 and 3180. The attached street trace starts at power-on and excludes the assisted inn branch.

The auxiliary Defend end picture has one more confirmed canopy phase for this pair. The check requires the complete picture digest on both sides of the separate canopy recording, matching sprite, palette and video memory in two pairs of 27 samples, plus the original actor, state and brightness checks. Native Defend and the other cartridges retain their earlier picture checks.

## Sequoia · three menu recordings and the shared inn

[Checks](sequoia.md) · [Replay tests](../tests/test_sequoia.py) · [Two guests](../tests/test_inn_party.py)

Run the same input with and without the [second observer](../tests/mesen/sequoia_menu.lua). Compare the 5D:FC00 anchor before checking the six 5D:FCB3 calls in each Spells route. The Skills upload occurs at 14,462. Verify that the two remaining queue fields change only on 14,463. Compare all menu and party snapshots. Retain Formation in the control for Equipment to Skills. In the town tests, require the two displayed numbers to match their respective Japanese source cells when their values differ.

## Pidona and Myules · prices and party checks

[Port](pidona-port.md) · [Exact and short balances](pidona-funds.md) · [Inn](inn-dialogue.md)

Compare every highlighted ticket against the original price column. Check arrival, party membership and balance on each voyage and refusal. Keep the unassisted Ryblov departure distinct from checkpoint balance tests. At the inn, check A, B, Leave and both low-funds replies. Inspect every guest and price digit. A full-health quote alone does not prove the fee was charged. Preserve the paid branch past the refusal and the original end of the choice list. Check 86C independently before treating the shared refusal as final.

## Redwood · alias persistence and battle timing

[Save matrix](myules-saves.md) · [Combined trial](redwood.md) · [Boss comparison](redwood-boss.md) · [Skills repair](redwood-skills.md)

Rebuild both matched controls and inspect every imported name in Party and Equipment. Check the eight assisted rolls against the natural Snes9x save, including the check bytes. Reload every alias on all three cores and preserve the read-only 8 KiB battery. Retain the two original 150-frame schedules. The longer one has ten more presses. Check the 884 branch independently when translating shared messages.

The two Kick turns change exactly 68 title frames. The new paired video must also match the original compressed palace dumps. Keep the 2,205 temporary work RAM differences separate from the checks on battle outcome and the 54 matching palace screens. The ordered offsets for 125,830 brightness writes match Hemlock. Exercise the 42-spell cutoff, including Sunshine at 36 and 31 pixels.

## Hemlock · combined timing and version checks

[Report](hemlock.md) · [Replay checks](../tests/test_hemlock.py) · [Battle comparisons](hemlock-actions.md) · [Myules dispatcher](../tools/myules.py)

Keep `e39e6b8f` as the earlier timing control. For `cd009fe8`, check the complete Supreme Balm stack after the action, the 18 Sylvan Dart uses, Faye’s third position, the three sets of 120 menu exits and the wide-name Monika route. Keep the cursor flash separate from message pixels. Verify 4CD, 4D1, 8BE and 8CE on controller input. Count visits only from cold boots and exclude the seven speaker substitutions. A selection at the interpreter’s exclusive end is still a return.

## Myules · branches and boundaries

[Traveling Myules](myules-pub.md) · [First contact](myules-chase.md) · [Faye](dogwood-faye.md) · [Journal](dogwood-journal.md)

Check the exact town match for the repeated pub greeting, the byte following the clue and the first successful press. Compare all eight first-contact replies, including the two distinct readings of 8D5. Check the return depth on every frame even when the next button is far away. Recheck the second interaction after the flag has been restored. Keep flag substitutions separate from the natural route count.

## Dogwood · actor positions and the gate

[Checks by image](dogwood.md) · [Earlier failures](../tests/test_dogwood.py) · [Integration](../tests/test_dogwood_preview.py)

Check Wind Dart from both the second and third enemy, with actor pointers 15A6 and 15B5. Keep unrelated high addresses on their original schedule. Check all eight forest routes and the entire 37,000-frame Monika route with an eight-letter custom name. For Balm, Faerie Stone and Celestial Dust, vary both exit presses over the same 120 schedules as Chestnut. Include both the measured contact frames and the cases that reach the end without contact.

Check the original gate at 496, including the taps before and after 18,807. Test the independently edited companion branch at 494 separately. The first 494 route uses an assisted party flag. Avoid attributing that outcome to an unassisted save.

## Chestnut · combined trial

[Results](chestnut.md) · [Tests](../tests/test_chestnut_preview.py)

Require the journal correction and both new palace records. Replay the army and street fight independent of the command overlays. Compare the full controller traces as well as the 121 spell cases. Check all three shortcut outcomes, including canceling. Reject the partial save result and the two known regressions.

Opening traces for the current tracker include the interpreter’s exclusive end pointer. Exclude frames parked at the limit, especially B6D at frame 17,619 of Katarina’s route. Check that the same input yields the original trace after removing the new column. Count the installed Steam records separately.

## Juniper Events · journal and technique dictionary

[Checks](preview-juniper-events.md) · [Tests](../tests/test_juniper_journal.py)

Compare all 41 conditions against the original ROM. Keep the natural Godwin-only route and the assisted 18-entry list with Maximus at position 11. Check that no technique column overlaps the table, compare all 456 records and apply the exported IPS to a clean unheadered Rev 1 ROM. Recheck the full byte stream against the expected image.

## Chestnut · nested dialogue and profile checks

[Checks by build](chestnut.md) · [Tests](../tests/test_chestnut.py)

Keep the assisted B60, nested B60 and B61 paths separate from cold controller coverage. Compare the complete dialogue state up to the first different input. Verify the item name after each edited name. Check the two placement counters, eight default profiles and extra equipment and star choices. Cover command cancel and both confirmed shortcuts in addition to opening the panel.

## Beech · threshold, character setup and shared scenes

[Report](beech.md) · [Tests](../tests/test_beech.py)

Test margin differences of ±9 and ±10 pixels. Keep Star Fixer and Sunshine as positive and negative examples. Compare each spell with the correct reference and check all five additional positions. Preserve the 45 setup VRAM checks, actor pose references and six camp routes. Check both shared scripts and the 318 palace markers. Retain the stricter forest comparison as a negative test and repeat all 120 two-button exits after the last item.

## Catalpa · palace names and wallet

[Evidence](catalpa.md) · [Tests](../tests/test_catalpa.py)

Compare all 42 edited palace runs with the matching underlying party and window borders. Retain both dropped-input controls. Keep the negative Skills VRAM check and the positive compact Funds checks, including the zero after 10,000 and the blended bsnes pixels. Every build must match the expected spell, item and save recordings.

## Magnolia · spell positions and automatic replies

[Verification](magnolia.md) · [Tests](../tests/test_magnolia.py) · [Spell matrix](../tests/test_sycamore_wide.py)

Retain the six item failures at C2:384F, the Parhelion timing control, the unclosed clock trace and lost-advance mutations. Check the 17 assisted names from the address through all four automatic holds and 19 frames after the next advance. Require matching spell outcomes, all 42 spells in Thomas’s first position, 31 item panels, 64 camp joins, eight forest runs, menu selectors and 27 reloads. The extra slot experiments have their own [controls](../work/magnolia_slots/proof/index.html).

## Sycamore · edited names and clocks

[Verification](sycamore.md) · [Palace and menus](../tests/test_sycamore.py) · [Save and animation tests](../tests/test_sycamore_saves.py) · [Story index](../tests/test_story_map.py)

Keep the Sarah and Monika failures as negative controls. Require six complete name routes, 64 word joins and 13 palace edits. Check the menu selector against Hawthorn and all eight field returns against Laurel. Compare each save screen to its approved reference. For the assisted clock recording, check all 418 video and party snapshots and the independent full-frame animation evidence. Count the repeated Thomas reply once.

## Hawthorn · campaign, lists and source coverage

[Rebuild and caveats](hawthorn.md) · [Combined tests](../tests/test_hawthorn.py) · [Script ledger tests](../tests/test_story_map.py)

Retain both failed width-routing controls. Pin the recorded command animation, 85 transient samples, all nine throne stops, three menu fixtures, actor and item states and 128 pairs of menu exits. Reproduce the control and trial independently. Recheck the [eight opening records](../work/story-map/hawthorn/index.html) against the selected cartridge’s directory, exclude pauses and reject a source record assigned twice to conflicting events. The current address evidence is partial. Track visible windows and alternate outcomes separately.

## Laurel · default names, Caldawing and spell labels

[Recorded checks](../work/laurel/clean/results.json) · [Camp tests](../tests/test_holly_monika.py) · [Integration tests](../tests/test_laurel.py) · [Reproduction](laurel.md)

Keep the failed warning delay and global cost hook as negative controls. Check one-pixel internal spacing, the left edge and 64 five-pixel gaps. Compare six keyboard routes, regular and slower reading, three palace fights, the nine arrival windows, 21 commands and both army results. Keep the [throne comparison](laurel-palace.md) separate and pin all 85 transient differences until explained.

## Larch · forest, palace, Equipment and six spells

[Rebuild](larch.md) · [Combined tests](../tests/test_larch.py) · [Branch tests](../tests/test_yew_rumors.py) · [Menu tests](../tests/test_larch_menus.py)

Verify both exclusive script ends, both Steam gender branches and every visible row. Check the normal controller route separately from the longer inspection holds. Require all 22 grants at their original frames. Compare the complete party and random cursor histories in order through the six custom-name routes, excluding the running clock. Test all 3,072 event lookups and both dispatch bitmaps. Retain the 18,347 army and 11,510 subsequent battle samples. Check equipment levels, slot changes, all legal stack counts, spell costs including all MP and zero MP, and 27 reloads. Keep the earlier independent 850 and 851 captures for negative comparisons.

## Yew · joined spell, item, transition and attribute checks

[Full matrix](yew.md) · [Emulator report](../work/yew/results.json) · [Early Sitrep presses](army-sitrep.md) · [Varying the menu exit](../work/ash-roam/index.html)

Require the original camp schedule except for the exact two recorded Ellen transitions on the pinned Yew image. Compare all buttons and random cursor bytes. Retain the failed Celestial Dust return as a negative test. Verify the independent two-button schedule against ten repeated delays. Never combine the overlapping schedules as independent samples. Check that each assisted item and spell test restores the expected inventory, HP and MP, and that no graphics transfer extends into visible scanlines.

## Ash · camp joins, two battles, party and save screens

[Reproduction](ash.md) · [Gallery](../work/ash/base/index.html) · [Integration tests](../tests/test_ash.py) · [Recipient comparisons](item-target-join.md)

Verify the actual ROM against its digest before comparing the six camp routes, all sixteen width residues, both army battles and eight forest schedules. Preserve input, party, reward and inventory checks. Keep later encounters visible in the report even when their variation is allowed. Test the save slots as well as the live party list whenever the name tiles are reused for numbers. The isolated Pine timing at frame 7,891 and the one-frame difference in Ash are explicitly recorded. Require all 187 group recovery updates to match the original counters and colors.

## Pine · army choices and post-victory timing

[Coverage and commands](pine.md) · [Army orders](army-orders.md) · [Radom](army-radom.md) · [Forest controls](item-forest.md) · [Combat graphics](combat-art.md)

Check each combined image against its own digest. Cover all four army choices and cancel, then compare every work RAM byte during the battle. Follow the party through eight assisted item uses and a return to the field. Check the reserve, rewards, party and roaming enemies after closing the inventory. The [Cypress experiment](../work/item-forest/index.html) demonstrates why a matching first fight alone is insufficient.

## Cypress · inventory, combat and the return to the field

[Checks and reproduction](cypress.md) · [Inventory and timing](stack-digits.md) · [Matrix](../work/cypress/fixed/verified.json)

The [six integration tests](../tests/test_cypress.py) include the rejected shared action hooks as a negative control. The paired ordinary forest routes now match. After an assisted item fight, extend the comparison beyond victory and the menu return. Compare the map entities and the next contact with an enemy. This longer check found a real timing difference even with the same inventory and damage.

## After Elm · joined shops and battle items

[Verification report](../work/shop-join/verified.json) · [Joined replay notes](shop-join.md) · [Catalog checks](shop-digits.md) · [Weapon mastery](weapon-skill-audit.md) · [Battle items](item-potions.md) · [Natural Sinon routes](tavern-84c-join.md)

The combined image passed 12 boots, nine save writes, 27 reloads, 171 save screens, six cold multi-file restarts, six name imports and a live battle name check. The game selected the expected bank and address on 473,605 text positions and 3,072 event lookups. Separate tests cover [the two additional healing items](item-wide-potions.md), [selling pages](../work/shop-join/page/index.html) and [inventory pages](../work/shop-join/field.html).

## After Elm · alternative inventory headings

[Before and after](../work/elm-banner/index.html) · [Reproduction and scope](inventory-heading.md) · [Machine-readable results](../work/elm-banner/join/results.json)

Each combined candidate passed 473,605 selector cases covering text positions and 3,072 event lookups. The trial compares 60 screens, then checks the field transition, all eight name-entry paths and 22 camp grants. The matrix for each choice includes nine writes, 27 reloads, six three-file restarts and six original or edited name imports. Julian’s edited battle turn matches the existing ABC sample at frame 10,460. All 16 assisted shop screenshots match across the two layouts. Both transaction traces match the Japanese control. See the [40 focused tests](../work/elm-banner/end-unit.log) and [1,168 distinct passing cases](../work/rowan4qa/end-heading.log) across the retained runs. This is cumulative coverage.

## Elm expanded trial

[Hardware build](preview-elm.md) · [Full measurements](../work/elm-tests/verified.json) · [Gameplay comparison](../work/elm-tests/use/index.html)

```sh
python3 -B -m tools.elm_preview --capture work/elm-new
python3 -B -m tools.elm_preview --recheck work/elm-tests --stage
```

The first command needs a new folder. The second rebuilds the ROM, checks retained recordings and stages an exact copy under work/elm-hardware. A different existing file is preserved. Both use the retained Juniper boot matrix, camp reference captures and earlier name comparisons.

- The selector reached all 3,072 destinations. The rendering sweep checked 244,226 positions and found 3,622 marked positions. Check all three new camp transfer routes plus six retained item cases.
- The paired Snes9x runs hold two advance pulses at the tavern. Both cartridges use the same controls. All 50,600 samples of 2,710 bytes match from frame 3,300 through 28,599. Inventory changes include 16 grants for Julian and six for Khalid. Compare all 12 screenshots and check the supply amounts independently.
- Twelve cold starts on three cores reproduce 36 Juniper captures. The save matrix includes nine writes, 27 reloads and 171 screens. Check six three-file restarts and six legacy or edited imports separately.
- Mesen checks every mapped help entry, the two-second turn, rapid selection, held directions, forgetting and relearning, reordering and the first encounter on returning to the field. All 2,443 modal frames retain identical actors, mode, cursor and sprite data. Check 1,132 visible help frames against exact graphics. A pair of screenshots can show opposite phases of a blinking hand even on repeats of one cartridge. Verify the exact differing coordinates and RGB values on both sides for three affected samples and repeat four frames later. Reject any additional change outside the separately checked description and animated portrait.
- [51 focused tests](../work/elm-tests/focused.log) and [nine new Elm tests](../work/elm-tests/unit.log) passed. [Discovery](../work/rowan4qa/all-elm.log) accounts for 1,160 distinct tests across successful runs through this trial. This is cumulative coverage. The release matrix remains a separate milestone.

## Juniper private build

[ROM and patch](preview-juniper.md) · [Playtest gallery](../work/juniper2/index.html) · [Recorded results](../work/juniper2/results.json) · [Keyboard checks](creation-delete.md)

```sh
python3 -B -m tools.juniper_preview --jobs 3
python3 -B -m tools.juniper_preview --recheck work/juniper2 --preview
python3 -B -m tools.creation_delete --stage
```

A fresh run creates an evidence directory. The recheck uses the private Rowan controls, the paired forest recordings and the Juniper cartridge reconstructed from the original. The final command verifies the isolated aligned 8 MiB keyboard build. Both commands check recorded hashes and use separate save locations.

- Four controller runs through the tavern check 28 exact text frames with default and eight-letter names. At the original input cadence, the kitchen branch ends four frames later and the ship branch 60 frames earlier. The route checks preserve all event IDs. A second run omits two scheduled advance pulses to compare the same game clock. The ROM adds no delay.
- Compare 2,710 bytes per frame for 46,654 frames across Julian and Khalid from the tavern exit through camp. For the first 329 frames the inactive five-byte return slot retains the two known source addresses. After that the complete observed ranges must agree. Check all 16 and six individual item grants.
- [Fast deletion](../work/creation-fast/verified/index.html) checks every frame of Julian and Katarina clearing and retyping a name. The [empty-field tests](../work/creation-empty/verified/index.html) include Start, OK, abandoning a name, re-entry and switching to the lowercase page.
- [58 focused tests](../work/rowan4qa/keyboard.log) passed. [Discovery](../work/rowan4qa/current-juniper.log) counted 1,126 distinct tests across the successful runs through Juniper, including [29 new cases](../work/rowan4qa/elm.log). The [next discovery check](../work/rowan4qa/total-arrival.log) covers 1,138 distinct tests including the [Elm merge](../work/rowan4qa/merged-elm.log), [rapid presses and name timing](../work/rowan4qa/fast.log) and [Sinon dialogue](../work/rowan4qa/end-juniper.log). Historical results are counted once. Run `python3 -B -m unittest discover -s tests -v` for a new full pass.

## Juniper experiments

[Read the progress report](../work/progress-linden-rowan.html). At the first review, [1,081 distinct tests](../work/rowan4qa/passed.log) matched discovery. The baseline ran 997 tests. Including the first three focused runs through 13:33 gives 1,040 distinct passes at Rowan. The [focused](../work/rowan4qa/focused.log), [repeat](../work/rowan4qa/repeat.log), [additions](../work/rowan4qa/new.log), [Juniper](../work/rowan4qa/juniper.log), [restorations](../work/rowan4qa/finish.log) and [paging](../work/rowan4qa/pages.log) runs overlap. Names are counted once. The full suite command below discovers later additions as well.

```sh
python3 -B -m tools.juniper_trial --council-only
python3 -B -m tools.juniper_merge
python3 -B -m tools.help_paging
```

The [additional test](../work/rowan4qa/merge.log) and [nine new cases](../work/rowan4qa/joined.log) raised coverage to [1,091 distinct passes](../work/rowan4qa/total_joined.log). The [four Grand Slam checks](../work/rowan4qa/grandslam.log) bring the [distinct total to 1,095](../work/rowan4qa/total_grandslam.log). The [combined replay check](../tools/juniper_merge.py) reads private Snes9x and Mesen captures. Compare the two image hashes, both checksum pairs, all 3,072 event destinations and 244,226 cursor decisions. Require 599 English draws and 21 live lookups per 852 replay, plus 13 council screens on each route and nine further screens on Julian’s route. The [gallery](../work/juniper-integrated/index.html) shows the Julian run with all changes.

The [combined evidence](../work/juniperqa/34d07bcb/combined.json) separates the council and MP image from its derivative trial builds. Require 3,072 selector checks and 244,226 cursor probes. The short Mesen fixture ended before the final speaker. Use 18,000 frames for the complete sequence. Require all 385 text draws, five live lookups, the nested return to 42:4682 and all 37 recorded page buffers. Compare the 1,031 menu data files and 102 transition frames against the expanded MP control. The two unassisted Snes9x routes additionally cover all 40 English dialogue screens and 15 unchanged controls.

The [forest timing study](juniper-drop.md) uses different inputs from the camp-room fixture. The comparison covers the full native award sequence, separately from the 45-sample receipt window and assisted alternate candidates. The baseline 8 MiB file is retained as evidence. The standard 4 MiB Rowan cartridge remains the playtest.

## Rowan preview

The [Rowan verifier](../tools/rowan_preview.py) reconstructs the Japanese source and the historical build chain, uses the exact Hazel recordings as controls and checks the results before export. Use a fresh directory for new recordings. The final command rechecks retained evidence and can refresh private files.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.rowan_preview --jobs 4
python3 -B -m tools.rowan_preview --recheck work/rowan4 --preview
python3 -B -m tools.juniper_trial --hardware-test
```

A fresh run expects the Hazel reference at `work/hazel2`. Pass a different verified reference with `--reference`. The **standard cartridge stays at 4 MiB**. The separately named 8 MiB file stays under work. The two ROMs have distinct save basenames.

- Check all 456 skill records through both pointer levels, 539 menu draws, 264 screenshots and 13 profile comparisons. Require a known complete walking pose for any moving portrait. Both third-row poses on the roster already occur in Spruce at ticks 296 and 325.
- Test WP through 255, current and maximum spacing, all six party members and wraparound. The independent label control keeps the number renderer unchanged while checking crowns on both rows. Check both direct switches and the fallback redraw.
- Require the [native tables and map data](rowan-audit.md), all [256 sprite streams](sprite-streams.md), positive and negative storage controls and the four post-battle scans. The independent list trace ends on FF after six reads on every scan.
- Compare all 15 [wallet cases](wallet-english.md), including zero, exact cap and excess. Check offered versus credited amounts. Check battle rewards separately in the ordinary case. The moving rooftop reply has a fourth documented capture position in the earlier Willow recordings. Keep the text, HP, command, frame and VRAM comparisons.
- Verify the [expanded controls](rowan-expansion.md) independently. A direct scene skips two conditional glyphs. Require both to appear in their nested calls.

The first Julian capture timed out after 12,615 frames. The incomplete run is archived separately. A fresh 14,000-frame replay completed before the full recheck and export. The [results](../work/rowan4/results.json) cover 53 routes, nine Mesen recordings and 36 core checks. The [story report](../work/steam-fidelity/index.html) tracks 113 matching passages and 17 earlier wording changes. The [Wind Dart comparison](wind-dart.md) checks both the normal and forced loadouts.

## Hazel preview

```sh
python3 -B -m tools.hazel_preview --recheck work/hazel2
python3 -B -m tools.event_rebuild
python3 -B -m tools.event_alignment
```

Keep Hazel as a historical reference. It adds three Thomas passages and ten-pixel LP digits. The full-bank archival decoder reproduces every Japanese record in the supplied image. Review alignment leads separately from the delivery count.

## Alder preview

The [Alder verifier](../tools/alder_preview.py) uses the [Spruce recordings](../work/spruce3/results.json) as controls. The second command records a fresh run. The third rechecks the retained captures before updating the private preview.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.alder_preview --jobs 4
python3 -B -m tools.alder_preview --recheck work/alder1 --preview
python3 -B -m tools.event_rebuild
```

The [main run](../work/alder/suite.log), [focused tests](../work/alder/focused.log) and [repeat](../work/alder/repeat.log) covered 913 distinct tests at export. See the [release log](../work/alder/rechecked.log) and [integrated evidence](../work/alder1/results.json). Retained controls came from earlier verified images. The independent [Spruce recheck](../work/alder/spruce-recheck.log) includes the corrected growth captions.

- Check 50 script routes, 1,654 markers, nine Mesen openings, 36 core comparisons, 27 reloads, 171 save screens and six three-file restarts. Compare the [Japanese event archive](event-rebuild.md) separately.
- Test [six camp routes](camp-alder.md) with 115,620 samples per cartridge and 231 screenshot pairs. Probe both pauses with 36 isolated presses. Verify five edited or default names against the complete tile buffers.
- Compare [26 party skill increases](gain-alder.md) and eleven solo labels. In the [controller-only victory](gain-alder-natural.md) require the exact sequence of 112 watched font reads at frame 12,460 as well as the battle and field results.
- Check [HP](digits-alder.md) over all 1,000 values and a 1,000 overflow input, seven panels and 102 transition frames. Recheck the creation timing, seeds and roster ages. Guard 91 candidate regions and audit 593 accesses.
- Compare [48 expanded scenes](alder-expansion.md) and 492 pages. Event 722 now runs through frame 9,120 on the Japanese, 4 MiB and 8 MiB images. Stale controls ending on frame 8,994 are excluded from reuse.

## Spruce preview

The [Spruce verifier](../tools/spruce_preview.py) rebuilds the cartridge and compares it with Linden in `work/linden1`. The first command runs the suite. The second records new evidence in a fresh folder. The third uses the retained evidence and refreshes the private ROM and IPS after all comparisons pass.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.spruce_preview --jobs 4
python3 -B -m tools.spruce_preview --recheck work/spruce3 --preview
```

See the [main tests](../work/spruce/suite.log), [focused tests](../work/spruce/focused.log), [release log](../work/spruce/rechecked.log) and [integrated results](../work/spruce3/results.json). The 850-test main run, 25 focused checks and [11 final integration tests](../work/spruce/ledger.log) covered 865 distinct tests. The retained run reused matching controls from the earlier previews. The ten-worker run hit a timeout in Julian’s opening at frame 12,615. The [repeat](../work/spruce/resume.log) started him from power-on and reached frame 14,000. The corrected expansion has its own hash and evidence in `expanded-final`. The earlier stalled experiment is excluded.

- Compare 50 routes, 1,626 markers, 36 core pairs and nine Mesen opening routes. The 19 opening lines are a subset of the passages. Verify 264 skill and spell screens, 539 draws, 27 reloads, 171 save screens and six three-file restarts.
- Recheck [Julian’s branch](camp-spruce.md), 71,020 field samples, 147 paired captures, three name substitutions and two early-button probes. Keep Thomas’s alternate branch in the [expansion comparison](spruce-expansion.md).
- Verify [twenty lower-name transfers](enemy-spruce.md), 45 upper-action buffers, [eight party awards](gain-spruce.md), twelve solo cases, eight item cases, thirteen payments and seven cost lists. Check 126 boss samples and 158 video memory captures. The moving roof window may occupy one of three exact recorded positions. Foreground, timing, tile and closing checks remain in force.
- Check [31 paired roster captures](digits-spruce.md), 124 ages, 68 uploads and eight startup seeds. Check the two preserved startup reads and 101 candidate regions against the Linden storage watch.
- Sweep the [expanded layout](spruce-expansion.md) on the same script content. Compare all 48 scene replays and both sets of three live-name captures.

## Linden preview

The [Linden verifier](../tools/linden_preview.py) rebuilds the 4 MiB cartridge, checks the matching Aspen recordings under `work/aspen3` and uses the original boss recordings under `work/grove3/boss`. Run the unit suite and record a fresh comparison with the first two commands. The third command rechecks the retained evidence and exports the private ROM and IPS.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.linden_preview --jobs 6
python3 -B -m tools.linden_preview --recheck work/linden1 --preview
```

The [release log](../work/linden/release.log) checks the union of the [main suite](../work/linden/suite.log) and the [focused run](../work/linden/focused.log) against current discovery. All 837 distinct tests passed. The main run covered 818 and the focused run covered 24, with five in common. The [additional run](../work/linden/observers.log) rechecks both expansion layouts after including the two earlier name lookups. The [results](../work/linden1/results.json) include the ROM and IPS hashes. Retained runs reused matching opening, name, camp, status and menu controls and a separate Aspen storage watch. Candidate recordings use the final Linden image. The experimental relocation has its own SHA-256 and evidence.

- Check all 1,615 text markers over 49 routes, 36 core comparisons, nine Mesen openings, 264 skill and spell screens and 539 draws. Recheck the eight protagonists, saved names, 27 reloads, 171 save screens and six three-file restarts.
- Match [71,020 field samples](camp-linden.md) across four routes, 143 unchanged screenshot pairs and the new supplies panel on both Julian schedules. Check all three assisted name cases through the call and return.
- Reconstruct [15 forest draws](action-linden.md), check 30 full action uploads and preserve the 126 assisted boss samples and 158 video-memory captures. Recheck the existing HP, drop and payment cases. The [eleven skill increases](gain-linden.md) use the game’s growth logic, as does the separate MP case.
- Verify [seven skill lists](skill-linden.md) across 56 rows and 282 trace events. Keep invalid costs caused by injected slots out of spacing decisions.
- Watch 125 candidate regions on Aspen. Retain all 594 observed accesses and protect the two battle-table regions. New code and graphics occupy 1,957 of 7,237 candidate bytes. The remaining 5,280 bytes include fragments and have only been observed on these routes.
- Verify the separate [expanded layout](linden-expansion.md) against this same release, including the nested Monika name and the original and fully populated direct tables.

## Aspen preview

The [Aspen verifier](../tools/aspen_preview.py) builds from the original inputs. It requires Birch recordings in `work/birch2` and the Japanese boss routes in `work/grove3/boss`. For a fresh run, use the first two commands below. To rebuild, recheck the archived run and export the verified cartridge and IPS, use the last command.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.aspen_preview --jobs 6
python3 -B -m tools.aspen_preview --recheck work/aspen3 --preview
```

The [release log](../work/aspen/release.log) checks the union of the [main test run](../work/aspen/verified-suite.log) and [27 focused tests](../work/aspen/final-focused.log) against test discovery. All 813 distinct tests passed. The main run covered 811 and the focused run included two later additions. The [results](../work/aspen3/results.json) identify the exact candidate. The retained run reused matching control recordings for Birch, the pilot and Japanese game, the Birch storage watch and pre-award checkpoints. The normal command records new controls where available. Use `--cached-controls` to reuse compatible opening and keyboard references.

- Verify [camp spacing](camp-aspen.md) on four controller routes and three assisted name cases. Require 143 screenshot pairs and all 71,020 paired frame samples. Julian must return from Garuda at 24944 and enter the camp at 25393 on both input schedules.
- Compare 49 event routes, 1,600 markers, 264 Skills and Spells screens and all 539 draws. Keep the original high-resolution numbers, field dialogue and battle costs.
- Compare all 126 boss action and health samples to Birch and the Japanese game. Check 158 full video-memory uploads against Birch. The rooftop reply moves diagonally. Require an exact screenshot from either verified Birch run as well as the correct text pixels, tiles, pause and close frames.
- Check [13 payments](reward-aspen.md), both ordinary victories, the [HP increase, eight item setups and five party formations](battle-aspen.md). The test compares 20 additional pairs of full forest video and sprite buffers. For HP, compare all five buffers through the first frame of erasure, with two preceding captures to keep the displayed frame current.
- Check nine writes, 27 reloads, 171 save screens and six three-file restarts across three cores. Test the name-entry palette and edited names through creation, combat and save/load.
- Check 128 candidate ranges in Birch and leave the three observed startup bytes unchanged. [Two complete battle-table regions](../tools/storage.py) remain protected. The first rejected build overwrote the FF terminator at FE:39AD and delayed the Garuda return by 239 frames. Resetting that byte in isolation would still leave adjacent data unverified. The final version places the digit routine at FF:F761 and the HP graphics at EF:DFC0.
- Verify the [8 MiB experiment](aspen-expansion.md) separately on the frozen Birch baseline. Only the verified 4 MiB image is eligible for the playable export.

## Birch preview

The [release verifier](../tools/birch_preview.py) uses the Willow recording under `work/willow5` and earlier Japanese boss captures in `work/grove3/boss`. Use `--reference` for another equivalent Willow directory. The first replay command creates new recordings. The second rebuilds from the project inputs, checks the archived run and exports the private ROM and patch.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.birch_preview --jobs 6
python3 -B -m tools.birch_preview --recheck work/birch2 --preview
```

The [release log](../work/birch/release.log) counts the union of the [main suite](../work/birch/suite.log) and [focused tests](../work/birch/focused.log) against discovery. The 763 main and 28 focused tests share five cases. All 786 distinct tests passed. The [replay report](../work/birch2/results.json) covers the exact cartridge. This run reused earlier controls including Japanese, pilot and Willow recordings, the Willow storage watch, controller and video references and pre-reward checkpoints. The optional `--cached-controls` can reuse previous matrix and keyboard controls. Every Birch candidate recording comes from the final image.

- [Attacks](action-birch.md) cover six newly widened frames with five names and four prior English action panels. Check the complete 2 KiB frame, both anchors, the white lettering, outlines and borders. All 126 action and HP records must match the Japanese source and Willow. Compare 158 pairs of full video RAM snapshots at fixed frames.
- [Victory messages](reward-birch.md) cover WP, Dragon Scale and 76 aurums on the regular assisted routes. Check MP, Fish Scale and 1 aurum using display substitutions. Exercise five digit widths and six more plural inputs. Sample the rooftop WP bubble four frames later to avoid capturing a partial draw.
- [The camp](camp-birch.md) has 143 pairs of screenshots from four ordinary controller routes and three separate assisted comparisons including two name edits. Check the new boundary in event 852 against both marker maps. Mikhail’s opening must execute 11 verified overflow lookups.
- Keep the [previous save, menu, battle and name checks](#willow-preview). The Willow watch covers 46 candidate regions. The two observed startup bytes remain reserved. Of the 5,728 bytes left in those regions, 3,253 went to new code and graphics. The 2,475 remaining bytes are scattered. Script space is counted separately.
- The [8 MiB trial](birch-expansion.md) moves 32 events with 777 markers to banks 42 and 43. Check both marker sweeps, 3,072 real and 3,072 synthetic selector entries, all 32 linked routes and 57 field, save and reload screens on three cores.

## Willow preview

Use the verified Maple recording in `work/maple1` or pass its equivalent with `--reference`. Keep the Japanese battle recordings in `work/grove3/boss`. The first replay command records a new directory. The second rechecks the archived Willow run and exports the ROM and patch after verification.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.willow_preview --jobs 6
python3 -B -m tools.willow_preview --recheck work/willow5 --preview
```

The [release log](../work/willow/release.log) counts the union of the [main suite](../work/willow/suite.log) and [Willow tests](../work/willow/fresh.log) against test discovery. All 758 distinct tests passed. The saved [replays](../work/willow5/results.json) used matching Maple, Japanese and pilot controls, including the original camp and battle comparisons and the read watch on Maple. The optional `--cached-controls` reuses matching earlier recordings. All candidate captures use the final Willow ROM.

- [Battle panels](action-willow.md) cover ten attacking enemy labels, four translated action appearances, eight target draws and seven Doppelslasher announcements. Compare 126 action and HP records with Maple and Japanese Rev 1. Check 98 pairs of complete video RAM snapshots for the three Gwayne turns.
- [Rewards](reward-willow.md) cover the two WP increases, Dragon Scale and the 76-aurum award. Use the separate checkpoint test for one through five digits. Check every digit, outline, background and neighboring tile.
- [Camp](camp-willow.md) covers four controller routes and three assisted name cases. Keep the full Khalid trace through the destination. A change to actor dispatch exposed a regression on frame 21283 even though both boss fights passed.
- The [Maple coverage](#maple-preview) continues for keyboard input, saves, party screens, battle effects, Skills and Spells. The main matrix covers 49 routes and 1,566 markers. The [separate expansion run](willow-expansion.md) checks 16 relocated events, a full directory and 57 field and file screens.
- The unmodified Maple read watch covers 65 candidate regions. After exclusions, 9,557 bytes were available there. Willow uses 3,525 bytes, leaving 6,032 scattered bytes. This excludes the script gaps and establishes coverage only for the watched routes.

## Maple preview

Use the verified Cedar recording under `work/cedar1` or pass its equivalent with `--reference`. Keep the original Japanese boss recordings in `work/grove3/boss`. The release command rebuilds from the project inputs and checks the replays before exporting.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.maple_preview --jobs 6
python3 -B -m tools.maple_preview --recheck work/maple1 --preview
```

The [verification log](../work/maple/verified.log) counts the union of the [main suite](../work/maple/base-tests.log) and [Maple tests](../work/maple/added-tests.log). All 732 distinct tests passed. The [replay results](../work/maple1/results.json) describe the exact combined cartridge. The recorded run reused matching Cedar, Japanese and pilot controls, including the keyboard input and camp baselines and the Cedar storage watch. The optional `--cached-controls` reuses the earlier matrix, natural forest and effect controls.

- [Names](creation-maple.md) cover eight defaults and startup seeds, 15 edit frames, 41 setup screens and five MM fields. Ten controller runs enter five spellings as Julian and Sarah. Check the live colored preview, full name pixels and the name read by the dialogue renderer. Compare five additional assisted battle headers. ABC still reaches the first battle via controller input.
- [Save and restart](../tools/maple_names.py) checks five game-written files against Cedar byte for byte and restarts each on three cores. The interrupt trace catches a partially published palette. The standard suite checks nine writes, 27 reloads, 171 screenshots, three-file overwrites and mixed English and Japanese slots.
- [Party and menus](../tools/skill_strips.py) verify both versions of the name field, the reused actor graphics in memory, 539 skill and spell draws, 264 list screens, ten natural menu screenshots and six party switches.
- [Combat](battle-maple.md) compares 126 action and HP records with Japanese Rev 1 and Cedar, seven speech timings, eight target draws and the two victory replies. Earlier command, actor and enemy checks still run, including 31 animation frames each for Stun, Miss and Blind.
- [Camp](camp-maple.md) verifies 71,020 frame samples and 127 screenshot pairs on four controller routes plus three assisted cases. The full matrix checks 49 event routes and 1,541 dialogue markers.
- The storage watch scans 69 candidate spans at least 96 bytes long. It reserves three additional observed bytes at FF:F760, F9:9E48 and FD:DFA0. Of 11,026 candidate bytes, 1,436 are allocated and 9,590 remain scattered. They require further checks on other maps. The script budget is separate.
- The [expanded trials](maple-expansion.md) check both the two-event direct table and a complete indexed pool. Only the 4 MiB cartridge is eligible for export.

## Cedar preview

Use the verified Grove recordings under `work/grove3` or supply an equivalent directory with `--reference`. Rebuild from the clean Japanese Rev 1 inputs. Add `--preview` to export only after the replay checks pass.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.cedar_preview --jobs 6
python3 -B -m tools.cedar_preview --recheck work/cedar1
```

The [combined recording](../work/cedar1/results.json) uses fresh Cedar runs. The optional `--cached-controls` reuses matching Japanese, pilot, Grove forest and battle effect controls. The recorded run also reused the seven Grove camp cases and two instrumented Grove boss fights. The [verification log](../work/cedar/verified.log) checks that the [main run](../work/cedar/base-tests.log) and [Cedar tests](../work/cedar/added-tests.log) together cover every discovered test. Count each test once.

- [Keyboard](creation-cedar.md) checks eight displayed defaults, 15 edit frames, 41 setup screens, eight startup seeds and five fields for MM across a save and reload. In party switches both cartridges use the updated high-resolution alphabet. The separate Grove forest comparison checks every letter in Monika and allows changes only in the two outer columns of M. All other surrounding pixels must match.
- [Commands](battle-cedar.md) and [boss targets](target-cedar.md) check the enlarged list, eight selection draws, seven unchanged announcements, both replies and the complete Grove event traces. Compare 126 action and HP records with Japanese Rev 1 as well. Keep the ten earlier action traces, 11 earlier enemy draws, 32 actor headers and the 31 frames each for Stun, Miss and Blind.
- [Mikhail’s promise](camp-cedar.md) checks four controller routes and three assisted cases. The previous script prefix moved by 210 bytes. The verifier shifts the previous ROM addresses while keeping WRAM references fixed. Check all 58 new dialogue markers and the live Loanne lookup. The full suite covers 36 core starts, nine Mesen openings, 49 event routes and 1,527 markers.
- Also compare 539 Skills and Spells draws, 264 screens, 18 heading views and six party switches. Test nine save writes, 27 reloads, six mixed-file restarts, six custom or legacy imports and the forest save.

### Short castle capture on Cedar

The [first screenshot](../work/cedar/early/0/passages840/cue1771.png) again showed a partial word at 1771. Unlike the [earliest Brook runs](#short-castle-pause), all four video-memory records were available. They matched every byte of the complete runs. Keep the same three-frame screenshot requirement. The [recorder](../tests/mesen/linked.lua) now pauses the host briefly on frames 1768–1773 to give Mesen time to deliver video during fast-forward. All [three fresh runs](../work/cedar/pace.log) passed with unchanged script calls, window logs, input and frame numbers, 12 complete tile samples and nine complete screenshots.

### Two discarded bytes at setup

In addition to 591 protected startup reads and the room read, the [Grove watch](../work/cedar1/space/watch4C0/access.tsv) caught F9:9E48 at frame 605 and E6:ED08 at frame 693. These are the high bytes of the last indexed 16-bit loads from the [star and weapon tables](../asm/creation_grove.asm). Both instructions immediately mask off the high byte before the store. The second byte also starts Cedar’s keyboard routine.

The [Grove](../work/cedar1/space/grove/edges.tsv) and [Cedar](../work/cedar1/space/cedar/edges.tsv) probes record the accumulator before and after each AND. The last star word is FF00 on both. The last weapon word changes from FF00 to A000. Both stores still receive 0000. The [verifier](../tools/cedar_storage.py) checks both instruction sequences, registers, addresses, input bytes and stored values. The full watch requires exactly 594 reads in order. Any additional read still fails.

## Grove preview

Use the clean Japanese Rev 1 image and the verified Brook recording in `work/brook1`. The checks compare menu screens, combat records and storage traces against that build. Supply an equivalent recording with `--reference` if needed.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.grove_preview --jobs 6
python3 -B -m tools.grove_preview --recheck work/grove3
```

Add `--preview` to export after verification. A fresh run with `--cached-controls` reuses verified Japanese and pilot recordings and the Brook forest menu. The [combined replay](../work/grove3/results.json) also reused the seven Brook camp controls. It recorded both the Japanese and Brook battle effects again. All candidate recordings use the final cartridge. See the [unit test log](../work/grove/full-tests.log) and [final verification](../work/grove/verified.log).

- [Character creation](creation-grove.md) covers 20 default, declined and custom setup screens plus 21 selection changes, eight startup seeds and the three walking poses for each actor. Retain the six party switches and 18 heading screens.
- [Battle names](battle-grove.md) checks 32 header draws, 78 command transfers and 29 screenshots. The ABC route retains the original keyboard name. Its new Snes9x reference differs only at Khalid’s name, within x31–85 and y7–21. All ten battle actions must match Brook, including the intermediate damage on Punch. The [assisted victories](battle-grove.md#victory-routes) compare 126 HP and action samples with Japanese Rev 1. The [enemy target test](target-grove.md) checks 11 target draws and nine combat samples.
- [Battle effects](../tools/grove_effects.py) compares 202 sprite, palette and VRAM samples directly to Brook. Also check the original Japanese image, with the expected English tiles loaded. On frames 11095–11097, after Stun, four background palette entries in Brook differ from Japanese. Both sets of values are checked explicitly. The sprite palette stays identical. Use the separate assisted Eye Gouge route for Blind. All three labels have 31 verified sprite frames each.
- [Mikhail’s reply](camp-grove.md) covers four normal input schedules and three assisted cases. Confirm the three pauses, both scrolls and live names. Check the 77 draw markers for the warning and reply on Mikhail’s opening, plus the greeting, Sinon response and departure. The overall replay covers 36 core starts, nine Mesen starts and 49 event routes with 1,469 markers. Repeat the [short castle pause](#short-castle-pause) three times.
- Compare 539 earlier Skills and Spells draws and 264 screenshots. Retest nine writes, 27 reloads, six mixed-file restarts, six custom or legacy name imports and the forest save. The [storage watch](../tools/brook_storage.py) protects 22 candidate regions on Brook and requires 591 startup reads plus one room read in the reserved areas.

## Brook preview

Use the original Japanese inputs and the verified Vale recording under `work/vale2`. The replay uses that recording for the earlier Skills screens and storage comparison. An alternate recording can be supplied with `--reference`.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.brook_preview --jobs 6
python3 -B -m tools.brook_preview --recheck work/brook1
```

Add `--preview` to export after verification. A fresh run with `--cached-controls` reuses matching Japanese and pilot traces and the Vale forest menu capture. The [recorded comparison](../work/brook1/results.json) also used the seven Vale controls from the standalone [camp replay](camp-brook.md). All candidate routes ran on Brook. The [650 existing tests](../work/brook/base-tests.log) and [15 Brook tests](../work/brook/added-tests.log) together cover every discovered test.

- [Opening roster](creation-brook.md) covers 31 screen pairs, 68 roster transfers, eight startup seeds, a declined confirmation and the eight-W name case. Keep the six party switches, ABC battle and Japanese name imports.
- [Battle comparisons](battle-brook.md) cover 876 paired samples on six new branches, 27 command transfers and five speech bubbles. The older techniques add 447 samples. Four sword tests replace one active battle skill after loading a checkpoint. The other six actions use normal input.
- [War camp](camp-brook.md) checks four controller routes and three assisted pairs. Track the 31 additional draws in Mikhail’s opening separately from the greeting, Sinon lookup and departure. The matrix covers 36 core starts, nine Mesen openings, 49 event routes and all 1,423 dialogue markers.
- Compare 539 earlier Skills and Spells draws and 264 screenshots with Vale. Repeat nine save writes, 27 reloads, six mixed-file restarts and the forest save.
- [Storage](../tools/brook_storage.py) checks 24 candidate regions on Vale. Require the 591 startup reads and one room read previously observed, then compare page 9 and the script traces with the ordinary Vale recording. Do not treat a clear watch on one route as proof of safety on every map.

### Short castle pause

Two early captures on line 58455 ended with part of “again” at [frame 1771](../work/brook1/first-840/cue1771.png). The complete word appeared on the [following frame](../work/brook1/first-840/cue1772.png). The [Names build](preview-names.md) previously showed similar variation. We did not collect tile records on those first two runs, so the cause remains unknown.

Brook now records three separate replays before the main group of workers. Each must reproduce the exact letter patterns in video memory on frames 1770–1773, including the final block, and the exact foreground in all three screenshots from 1771–1773. The first full recording supplies the event 840 comparison. All twelve tile samples and all nine screenshots passed on the [instrumented runs](../work/brook1/castle/0/passages840/cue1771.png). The interpreter advances on frame 1772 in every recording. Retain the early failures in `work/brook1/first-840` and `work/brook1/repeat` for comparison.

## Vale preview

Run the full offline suite and the emulator replay from the project root. The last command verifies the existing [Vale captures](../work/vale2/results.json) without launching new games.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.vale_preview --jobs 6
python3 -B -m tools.vale_preview --recheck work/vale2
```

The [recorded checks](../work/vale2/confirmed.log) cover 650 distinct offline tests. The [full run](../work/vale2/tests.log) passed 648. Two tests added during that run passed in the [startup watch](../work/vale2/watch-tests.log) and [replay timing](../work/vale2/linked.log) suites. The first deep852 replay reached the wall timeout under load. The [rerun](../work/vale2/retry.log) completed all 16,500 frames with the original inputs and checks. Long replays now scale the timeout with their frame count. The six [branch checks](../work/vale2/branch.log) also passed after isolating the branch frame limit from the optional override.

Add `--preview` to export the ROM and IPS after verification. A fresh run uses the prior Skills recordings in `work/ridge2`. Supply `--reference` for another verified Ridge run. The recorded run reused matching Japanese and pilot comparisons, Ridge camp captures and the Ridge forest menu control. The candidate side ran on the final Vale image.

- [Character selection](creation-vale.md) checks all eight startup seeds, 68 transfers, a declined confirmation and a custom eight-W name. Compare six party switches, the forest save and all nine Skills headings.
- [Martial arts and wards](tech-final.md) check 98 draws and 63 screenshot pairs. The older Skills and Spells lists check another 441 draws and 201 screens against Ridge. Keep the unmodified Squall and Sweep test as a separate comparison.
- [Monika’s introduction](camp-vale.md) checks 99 pairs of field screenshots and three assisted room scenarios. The ordinary opening replay checks 19 translated draws in this speech separately from the greeting and departure. Check all 1,392 markers across the 49 event routes.
- The [storage check](skill-strips.md#vale-layout) expects 592 reads in the expanded watch on the route through event 4C0. Compare the trace, window timings, call log and page 9 buffer with the ordinary replay. Reject any extra access or missing startup read.
- Verify 36 core starts and nine Mesen openings. Repeat nine save writes, 27 reloads and the six mixed-file restarts. Keep imported Japanese names and custom English names in the same test.

## Ridge preview

Run the unit tests and the combined emulator comparison from the project root.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.ridge_preview --jobs 6
python3 -B -m tools.ridge_preview --recheck work/ridge2
```

The last command rechecks the recorded [Ridge run](../work/ridge2/results.json). Add `--preview` to a successful replay or recheck to refresh the private image and IPS. The original run reused the Japanese and pilot references, the matching Summit camp controls and the identical menu controls from the first candidate. The two-event expansion experiment uses the verified [Harbor recordings](../work/harbor3/results.json) independently of the Ridge cartridge.

- The [menu tests](tech-next.md) compare staging buffers before and after every draw. They cover all 42 spells and 17 pages of equipped techniques. Category headings use a separate route with Khalid’s original techniques. The [profile checks](creation-lower.md) compare video memory, the default starts, a declined confirmation and the eight-W name case.
- The short Mikhail opening capture includes seven draws of the departure speech. Check those exact frames separately from the 11 greeting draws. The full [camp checks](camp-north.md) use 95 pairs of controller screenshots, with additional assisted tests for changed names.
- Verify the original pixel comparison for line 48606. The second replay of event 4C0 watches the 39 new Skills regions, including HiROM aliases. It requires exactly one read of FC:F279 at frame 9,385 and no accesses to the new regions. It compares the interpreter logs and tile buffer with the uninstrumented run.
- The [direct directory trial](event-direct.md) checks both native fallback and a fully populated directory. The independent [strip reader](skill-strips.md) is tested separately from playable export.

## Summit preview

Run `python3 -B -m unittest discover -s tests -v` and `python3 -B -m tools.summit_preview --jobs 6` from the project root. The [runner](../tools/summit_preview.py) records fresh captures and compares the separate bank experiment with the verified [Harbor recordings](../work/harbor3/results.json). To check the original [Summit results](../work/summit1/results.json) again, use `python3 -B -m tools.summit_preview --recheck work/summit1`. Add `--preview` to either runner invocation to export the verified 4 MiB ROM and IPS. The exporter checks an application to clean Rev 1 and preserves older files.

The first run used matching Japanese and pilot references and checked Harbor camp controls. The profile and skill controls remove the corresponding feature from the new image. The comparison for party switching also removes the new creation call, which depends on the direct redraw routine. The new five-list test is accompanied by the earlier seven weapon lists and six spell schools, including checks of both staging buffers at every draw. [Character creation](creation-stats.md) checks all eight default seeds, rejection and a maximum-length name. The separate ABC encounter and save tests retain their original references.

The [escort test](camp-request.md) checks 83 paired controller screens and three assisted name cases. In the deep 852 replay the full 14-block row scrolls on the final block. The verifier checks the exact frame, cursor, window and return two frames later. Other blocks retain their same-frame check. The [event bank test](event-bank.md) runs independently on Harbor, with the old script locations erased and the directory in bank 41. Its report appears alongside the combined results.

## Harbor preview

Run the unit tests and combined emulator replay from the project root.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.harbor_preview --jobs 6
```

The [runner](../tools/harbor_preview.py) prints a fresh capture directory. For the original run use `python3 -B -m tools.harbor_preview --recheck work/harbor3`. Add `--preview` to either runner command to export the verified ROM and IPS. The export leaves earlier previews and save files in place. The [results](../work/harbor3/results.json) include hashes, paired checks and both experimental storage reports.

The initial run reused the matching Japanese and pilot recordings plus checked Relay controls for the camp. Fresh runs record both sides. The [name test](creation-profile.md) compares all eight choices and cancellation, Snes9x startup seeds, an eight-letter name and the established four-frame ABC encounter references. The [Skills test](tech-list.md) equips seven lists temporarily. A second test replays all 42 spells through the same dispatcher, with exact staging buffers on both images. The controller-only party replay checks Squall and Sweep without changing the lists. Thomas’s walking poses on the wrap and confirmation screens must match previously observed portraits. The rest of the screen retains the normal comparison.

The [camp test](camp-podorui.md) checks the timed pause, automatic line break, wait for input, script return and live name. Mikhail’s opening references the greeting relative to the validated start of event 852. Preserve the separate 49-scenario dialogue matrix and the three-core save suite. The [temporary storage cartridges](harbor-storage.md) check decoded bytes in Mesen and a directory at 41:0000 in Mesen, bsnes, bsnes 2014 Accuracy and Snes9x. Only the 4 MiB combined test image is exported.

## Relay preview

Run `python3 -B -m unittest discover -s tests -v` and `python3 -B -m tools.relay_preview --jobs 6`. The [runner](../tools/relay_preview.py) uses a fresh directory for a new run. Use `python3 -B -m tools.relay_preview --recheck work/relay1` to validate the first [Relay](preview-relay.md) captures again. Add `--preview` to either runner invocation to write the verified ROM and IPS beside Atlas.

The original run used the matching Japanese and pilot reference recordings and hash-checked Atlas camp controls. The normal runner captures both sides from scratch. Each component comparison restores its original call sites and data while retaining the other changes. The creation test covers all eight default choices and a rejection. The switch test compares the English header at every intermediate frame. The spell sweep selects all 42 rows and wraps in each school. A second run follows the controller path without granting spells. The save tests include an independent Snes9x restart in Sinon Woodlands.

The opening verifier checks the full new confirmation trace before normal event dispatch. In Mikhail’s opening it checks the new greeting and first wait separately from the 19 static opening passages. The [camp comparisons](camp-advance.md) include three assisted name substitutions and four controller runs. The [capacity check](../tools/relay_build.py) compares both marker maps and the event directory against the cartridge and checks each free script interval.

## Atlas preview

Run `python3 -B -m unittest discover -s tests -v` and `python3 -B -m tools.atlas_preview --jobs 6`. The [runner](../tools/atlas_preview.py) prints a fresh work directory. To check the original captures again, run `python3 -B -m tools.atlas_preview --recheck work/atlas3`. Add `--preview` to either invocation of the runner to export the ROM and IPS after verification. This leaves the previous builds and saves in place.

The initial [Atlas run](preview-atlas.md) reused hash-matched pilot and Japanese references and the Field control captures for the camp. Atlas ran fresh. A normal run generates both sides. It checks nine Mesen openings, 36 core comparisons, 49 scripted routes, the entire 3,072-entry event directory and all 1,253 translated drawing markers. Four controller paths cover the camp with 71,020 frame samples. Three assisted comparisons exercise live names. The Japanese, Field and Atlas save checks cover nine writes and 27 reloads across three cores. The unchanged Loanne Palace screens retain their Field references.

The paired menu tests remove one component at a time. The [location sweep](../tools/place_check.py) covers both callers and all 256 indices. An independent [forest save](../tools/forest_save.py) compares unmodified controller runs on Snes9x through a restart. The status test checks all 28 titles, opening profile and transition into equipment. An additional six-member test steps through the entire party and checks intermediate title frames. The spell test opens each party member’s list and checks Thomas’s fallback to Sweep. His first frame can show either of two known portrait poses.

## Field preview

Run `python3 -B -m unittest discover -s tests -v` and `python3 -B -m tools.field_preview --jobs 6` for the [Field preview](preview-field.md). The [runner](../tools/field_preview.py) prints its working directory. Add `--preview` to export the checked files. Use `python3 -B -m tools.field_preview --recheck work/field3` for the initial Field recordings, or supply another complete run directory. The command reconstructs the ROM, checks its identity, verifies the captures and writes the report and galleries.

The menu comparisons isolate the changed calls. The Skills control retains the equipment reader, and the equipment control retains the Skills graphics transfer. The [field replay](../tools/field_check.py) checks 54 screen pairs and all 32 formation records. The [save comparisons](../tools/slot_check.py) keep Roster as the previous version and require the file screens to match exactly. The [custom-name replay](../tools/player_check.py) has a separate extended Field schedule. The earlier Names and Roster checks keep their original frames.

## Roster preview

Run `python3 -B -m unittest discover -s tests -v` and `python3 -B -m tools.roster_preview --jobs 6` for the [Roster preview](preview-roster.md). The [runner](../tools/roster_preview.py) prints its working directory. Use `--recheck work/roster1` to verify existing recordings from the first run or substitute the new directory. Add `--preview` to publish the named ROM and IPS after verification. The runner writes a JSON report in that directory and a [self-contained gallery](../work/roster-preview.html).

The [save checks](../tools/slot_check.py) reuse the original screen hashes outside four edited screens per core. The [new references](../tests/mesen/roster-slots.json) cover menu, slots, saved and load. Additional controller checks compare exact Bold pixels, both highlight colors, unchanged data on cancellation and all three file choices. The custom-name compatibility tests and the three-file Snes9x tests use separate temporary saves.

## Names preview

Run `python3 -B -m tools.names_preview --jobs 6` for the [combined keyboard and battle checks](preview-names.md). Add `--preview` to publish after verification. The [runner](../tools/names_preview.py) supports `--recheck "<run directory>"`. The keyboard-to-battle path uses only controller inputs. The seven additional battle widths and the post-load dialogue command use assisted fixtures. The [slot tests](../tools/player_check.py) also check six imports of English and Japanese custom saves on three cores.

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

For all 511 gameplay, boot and save runs plus four exhaustive Mesen lookup tests, run

```sh
python3 -m tools.regression --bold --integrated --directory --storage --saves --references --font --relocation --battle --jobs 8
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

The 233-session command compares 1,447 images or regions. The separate builds account for 1,032 comparisons across 98 Mesen opening checks, 40 first-line checks, 87 storm checks, 119 live name checks, 127 upper window checks, 145 complete Mesen opening checks, 60 full opening frames on the three cores, 48 checks in the bank FC relocation sessions, 26 checks in the two opening layout replays, 34 additional dialogue checks, nine English cartridge checks, six checks during the font preview runs, nine relocated scenes or regions, 72 core boot frames, 18 full English room frames on those cores, 24 save and 90 restart screens, two battle labels, nine Tomahawk checks and nine business screens. The combined build adds 154 Mesen checks, 114 core boot and scene checks and 147 save and restart checks. The optional English reference adds nine more for 1,456. The Bold build and the storage, directory and integrated trials each add another 415, bringing the full count to 3,116. Spanish checks the renderer calls and game state. Its screenshots are diagnostic only. Some checkpoints repeat with different SRAM fills. These totals count comparisons. Some scenes appear more than once.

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

## Three-event build

Run `python3 -m tools.ride_check "<passing Bold directory>" --jobs 8` after the two-event `--bold --saves` run. This [separate suite](ride.md) exercises the three-event reference in 47 gameplay and startup sessions, 36 save sessions and two CPU sweeps. Its report and [gallery](../work/monika-ride.html) are separate from the earlier tests.

## Four-event build

Run `python3 -m tools.arrival_check "<passing ride directory>" --jobs 8` with the output of the three-event suite. The [arrival suite](arrival.md) checks the first two tavern speeches against the preceding build. It includes six fresh tavern references, 41 paired cases, six additional libretro runs, 36 save sessions and two selector sweeps. Open [the comparison](../work/arrival.html) for the two arrival windows.

Run `python3 -m tools.exchange_check "<passing arrival directory>" --jobs 8` to check the [exchange reference](exchange.md). The suite compares the 41 existing cases, adds two pairs for Thomas and Ellen with unedited names, and runs six additional core sessions, 36 save sessions and two selector sweeps. The [gallery](../work/exchange.html) shows the overlapping windows and the handoff to Japanese.

Run `python3 -m tools.kitchen_check "<passing exchange directory>" --jobs 8` for the [kitchen reference](kitchen.md). It checks 44 paired cases, including an eight-character Sarah, plus six additional core sessions, 36 save sessions and two selector sweeps. The [gallery](../work/kitchen.html) shows both pauses, the window in motion and both branches.

Run `python3 -m tools.ship_check "<passing kitchen directory>" --jobs 8` for the [ship reference](ship.md). The 44 paired cases cover both exits and include default and edited names. Six further runs check Julian on three libretro cores. The suite also repeats 36 save sessions and two selector sweeps. The [gallery](../work/ship.html) shows the ports, both answers and the transition to Japanese.

Run `python3 -m tools.ending_check "<passing ship directory>" --jobs 8` for the [current playable build](tavern-end.md). The 45 paired cases add an eight-character Julian and check the final five pauses. Six additional core runs continue into event `84C`. The suite repeats 36 save sessions and two selector sweeps. The [gallery](../work/tavern-end.html) includes both versions of Julian’s name.

Run `python3 -m tools.batch` for the [offline dialogue measurements](batch.md). Row encoding and pixel checks do not require an emulator.

Run `python3 -m tools.window_batch` to generate the [window analysis](batch.md#using-the-sfc-window-table). Run `python3 -m tools.window_check --jobs 6` to replay ten Japanese sessions and two castle trials in Mesen. The [gallery](../work/window-review.html) contains four screenshots and the proposed English rows. The [pinned checks](../tests/mesen/windows.json) cover the replay counts and screenshot masks. Neither command exports a build.

Run `python3 -m tools.linked_check --jobs 4` for the [linked event checks](batch.md#linked-events). Four separate Mesen sessions share a 528-step room trace. Two follow Japanese calls through the first returned pause. Two compare Japanese and English crew dialogue through the end of the event. The [reference](../tests/mesen/linked.json) pins the trial image, event traces, stack records, tile dumps and the lower 128 rows of each screenshot. The light above the text animates independently. The [gallery](../work/linked-review.html) embeds all six full captures. These sessions use the room interaction to trigger the scripts and run separately from the release matrix.

Run `python3 -m tools.branch_check --jobs 6` for the [inline branch checks](batch.md#inline-branches). Two Japanese runs verify the word selected by flag A9, the return address and the resumed cursor. Four runs pair the original bargaining menu with a temporary English counteroffer on both choices. The checker compares command addresses, frames, selected rows, amounts, all 108 English tiles and the handoff to event `046`. The [references](../tests/mesen/branches.json) cover the event and stack traces, screenshots below the animated room light and tile dumps. Menu comparisons normalize only the brightness of the red selection while checking its shape and row. The [gallery](../work/branch-review.html) embeds eight full screenshots.

Run `python3 -m tools.alphabet_check --jobs 4` for the [expanded Bold checks](batch.md#expanded-bold). Four Mesen sessions verify 432 sample tiles and 224 tiles for the timed Masquerade speech. The checker compares 202 dispatch and return records per language, including saved script addresses and limits. The [references](../tests/mesen/alphabet.json) pin the images, screenshots below the animated light, tile dumps and traces. The [gallery](../work/alphabet-review.html) includes a searchable Mode 5 preview. Unit tests check each character at 16 block offsets, preserve the playable width and mask tables and check 159 name widths against the business menu budget.

## English after a call

Run `python3 -m tools.return_check --jobs 6` for the [script address checks](batch.md#english-after-a-call). The [references](../tests/mesen/returns.json) cover 14 temporary cartridge hashes, eight Mesen sessions, 44 screen and tile captures and all call records. The screen checks omit only the independently flickering 6 × 7 room light. The [gallery](../work/return-review.html) includes 12 screenshots and four complete text layers from video memory.

Each pair must agree on transfers, frame numbers, stack depth, saved addresses, script limits and window selection after accounting for the relocated commands. The observer checks each entry into the Japanese renderer at `FF:1FFC` against the glyph trace. The tests require all 57 English blocks to take the custom path and all 363 other draws in the trials to use the Japanese path. The Masquerade pair must also reproduce the existing alphabet references. [Unit tests](../tests/test_returns.py) cover interval boundaries, invalid tables, dispatch padding, the gaps between replacements and RAM names.

## Voices in the dark

Run `python3 -m tools.rescue_check --jobs 6` for the [rescue branches](batch.md#voices-in-the-dark). Four Mesen sessions pair each Japanese route with a temporary English trial. The [references](../tests/mesen/rescue.json) cover both trial images, the interpreter and event traces, and 86 full screenshots with matching tile captures. The checker verifies all 460 tile positions across the five English passages, including unused space. It checks every other captured page against Japanese. The [gallery](../work/rescue-review.html) embeds ten full frames.

Four more Japanese runs start `48F` from the room interaction and vary the input at `7E:F300` for the indirect reader. They check the live cursor, RAM buffer length and return to `FB:334C`. The [unit tests](../tests/test_rescue.py) check pointer byte order, empty input, malformed commands, both outgoing jumps and the timed one-row window. The checks stop before playing through the following events.

## Items and equipment

Run `python3 -m tools.party_check --jobs 5` for the [inventory and equipment checks](batch.md#items-and-equipment). Nine Mesen runs cover two paired Eraticator paths and five Japanese controls. The [references](../tests/mesen/party.json) pin the temporary cartridge, call and event traces, inventory snapshots, and seven pages per language on the reward path. The checker compares all 108 tile positions for the English reply and retains the six surrounding Japanese pages. The screenshot comparison excludes the room’s small flickering light. The [gallery](../work/party-review.html) embeds four captures.

The [unit tests](../tests/test_party.py) check branch destinations, truncated operands, command boundaries, a duplicate or missing reward, unexpected inventory writes and the storage limit. The equipment fixtures seed a single party member in temporary emulator memory. Natural party recruitment, full quest routes and hardware remain open.

## Dialogue choices

Run `python3 -m tools.menu_check --jobs 7` for the [six menu events](batch.md#dialogue-choices). The [controller script](../tests/mesen/menus.lua) starts at the room interaction with controlled flags. Sixteen Mesen sessions pair every battle and training selection in Japanese and English. Ten Japanese sessions cover three choices each in `033` and `447` and both queued actions in `478` and `528`.

The [references](../tests/mesen/menus.json) cover both trial images, event transfers, Japanese dispatches and menu video memory. Each pair must agree on dispatch timing, destinations, saved returns and window selection through the first command after selection, accounting for relocation. The checker compares the 224 tile patterns on each English screen against Bold, checks the tile indices and palettes of the drawn blocks and verifies the visible letters and highlight. The [gallery](../work/menu-review.html) embeds all 16 paired captures. [Unit tests](../tests/test_menus.py) cover original bytes, table lengths, inherited windows and trial edits.

## The Tornado

Run `python3 -m tools.grant_check --jobs 7` for [the Tornado scenes](batch.md#the-tornado). Nine Mesen sessions use the room interaction. Two Japanese and English pairs exercise the call to `853` and the jump to `858`. The [gallery](../work/tornado-review.html) shows the two replies side by side and includes the Japanese pages before and after them.

The [references](../tests/mesen/grants.json) pin the trial image, event transfers, inventory snapshots, interpreter dispatches and the 28 supply-route captures in each language. The checker compares 808 interpreter records on the supply route and 776 on the alternate route after accounting for relocation. It verifies all 108 tile positions on each of the two English pages, including unused space. White foreground masks across the full frames exclude the changing lamp colors. Only pages 21 and 25 may change. All 27 pre-branch tile captures on the alternate route must match their respective supply runs.

Five more Japanese runs cover the clear in `858`, ordinary grants in `853`, a packed bag, a capped stack and a capped grant in `859` that leaves a newline without an active window. The [fixture](../tests/mesen/grants.lua) changes the bag just before the last grant in the three stress cases. The [unit tests](../tests/test_grants.py) check window states, jump destinations, malformed grant paths, inventory changes and the draw budget. The replays stop at specific interpreter checkpoints. Full playthroughs and hardware checks remain open.

## The arrest and a changing name

Run `python3 -m tools.extended_check --jobs 7` for [the three extended commands](batch.md#the-arrest-and-a-changing-name). The [room fixture](../tests/mesen/extended.lua) sets the flags for the tested paths and varies the inputs to the original handlers. The [references](../tests/mesen/extended.json) cover two temporary images, Japanese command and event traces, memory snapshots, white foreground pixels and video memory. The [gallery](../work/extended-review.html) embeds ten full frames.

- Four arrest runs pair Japanese and English with the usual inventory and a second case with protected equipment and nearly full storage. Each pair compares 460 interpreter records, 17 screens, all eight worn slots, 32 bag slots and 256 storage counts.
- Two Japanese runs check the transfer from `412` through `B59` into `B60` and an addition with a carry across the low word.
- Six runs pair both languages with a table name, an eight-byte RAM name and an empty name. The checker compares ten pages per run and verifies the name buffer, glyph addresses, return address and cursor. Each English span has its own expected event ID because a call separates the speeches.

[Unit tests](../tests/test_extended.py) cover command boundaries, protected items, storage saturation, carry, empty names and both speaker switches. The tests start at the room interaction. Natural routes, other party compositions and English name entry remain open.

## Bank and ending

Run `python3 -m tools.bank_check --jobs 8` for 16 Mesen sessions covering [the last two sample events](batch.md#bank-and-ending). The [fixture](../tests/mesen/bank.lua) enters the original script from the room interaction and seeds the wallet and savings or the test name. [Controller input](../tests/mesen/menus.lua) selects the bank rows. The [gallery](../work/bank-review.html) hides the ending behind a spoiler toggle.

The [references](../tests/mesen/bank.json) cover both temporary images, event and command traces, bank balances, menu tiles and the six timed snapshots per ending. The bank checker validates the initial comparison, both selected rows, the wallet plus savings before the cap, the destination event and the final balances. It checks the prompt, both labels and the selected palette. The full-wallet run bypasses all three replacements.

The ending checker models every original Japanese draw. The paired replays verify the original name bytes and draw times with the name cursor adjusted for the English lead-in. They compare all 148 English block visits, the 4 or 8 stock name glyphs, the saved return to the narration and the six waits. For each timed screen, the checker builds the expected English foreground, Japanese name, outlines and tile numbers for all rows drawn so far. The final pause must keep row twelve visible. [Unit tests](../tests/test_bank.py) cover both gate targets, invalid templates, wallet conservation, drawing budgets and name space.

## Longer dialogue

Run `python3 -m tools.window_batch` to refresh the local candidates. Run `python3 -m tools.longer_check --jobs 8` for [44 Mesen replays](../tools/longer_check.py) and the [gallery](../work/longer-review.html). The [unit tests](../tests/test_longer.py) compare the 29 additional replacements against the exact timing baseline, Steam wording, window limits, unchanged prior payloads and [reference cartridges](../tests/mesen/longer.json). The castle and return suites request the exact timing baseline to keep their earlier trials reproducible.

Two sample runs show all 29 passages with matching slot, size, implicit opening behavior, wait or input pause and close. They check visible pixels, tile data, marker visits and controller timing. Another 42 sessions run the Japanese and English event scripts in pairs. Event `840` runs during startup and must enter `841` on frame 3474. The room interaction starts the other 20. The [fixture](../tests/mesen/linked.lua) sets flags for `54E`, `5B8`, `636` and `722`. Each pair checks the actual text addresses, retained event ID, window state, wait and close through the last target line. See [timing changes and placement limits](batch.md#longer-dialogue). The suite leaves the playable pilot unchanged.

## Combined dialogue, inventory and sprites

Run `python3 -m tools.command_preview --jobs 6 --preview` for the [Commands cartridge](preview-commands.md). The [runner](../tools/command_preview.py) checks 99 passages beyond the pilot, including one window clear before a name. It compares 259 equipment and inventory frames, 16 shop pairs, three equipment core frames and 18 battle rows. The [camp check](camp-trial.md) covers 3,072 selector lookups, 24,576 routing addresses and 224 speech tiles plus four controller schedules. The two assisted boss victories, status effects, map windows, opening routes and slot-one saves remain required. The [offline checks](../tests/test_item_stats.py) include clipping on shields, the profile timing regression, the rotating Tomahawk handle at scanline 182 and patch reconstruction.

Use `python3 -m tools.keyboard_preview` for [the keyboard ROM and IPS](name-entry.md). It replays the six custom names with fixed and proportional widths, verifies default Sarah, restarts Snes9x and checks the restored slot through a separate Mesen name lookup. It writes to `build/keyboard-trial` to keep its saves and images separate.

Use `python3 -m tools.plus_check --menus --jobs 6` for the [shop and battle preview](preview-menus.md). It runs the expanded matrix and 12 additional Mesen sessions. Six shop sessions compare 16 pairs of screens, quantities, prices, wallet and item state. Two opening battles compare the expanded and menu cartridges through Tomahawk. Four assisted victories verify both boss fights and replies against Japanese Rev 1. Add `--preview` to write the Menus ROM and IPS alongside the pilot in `build/latest-build`. [Offline tests](../tests/test_shop_prompts.py) guard the shared labels, price rejection, selection colors, unchanged readers, audited image and export checks.

Run `python3 -m tools.field_dialogue` for the [forest and war camp comparison](../work/field-dialogue-review.html). The [nine Snes9x sessions](field-dialogue.md) cover three heroes on the four-event pilot, expanded preview and menus preview. The checker verifies the event and map changes, the player coordinates, six lines at 11 pauses and the later scene. A separate offline test assembles a candidate line with a clear after its pause. The preview leaves that candidate unchanged.

Use `python3 -m tools.name_entry` for the [separate keyboard trial](name-entry.md). Check the 52 letter masks, both case tabs, the eighth and ninth keystrokes, the unchanged Sarah path, dialogue substitution and a new Snes9x process loading a renamed save. Earlier readers and other player name screens need more coverage.

Use `python3 -m tools.plus_check --expanded --jobs 6` for the [expanded preview](preview-expanded.md). This adds the reviewed inventory records, covers all 255 bag IDs and checks BLIND from a separate checkpoint on each cartridge. Use `--preview` to export into `build/preview-expanded`. [Offline tests](../tests/test_expanded.py) verify the full strip allocation, all rendered names, bounds, exact ROM and IPS and the graphics tile changes.

Run `python3 -m tools.item_fields` for the [shop and battle fields](../work/item-fields.html) and `python3 -m tools.popup_outcomes` for the [battle status and evasion comparisons](../work/popup-outcomes.html). These use assisted setups and separate fixtures. The item review checks optional comparison-patch evidence with `python3 -m tools.item_review`. The expanded builder uses the reviewed SFC and remaster records.

Run `python3 -m tools.plus_check --jobs 6` for the [combined preview matrix](preview-plus.md#reproduce-the-checks). This includes the dialogue trials, original-map checks, boot routes, private save transfers, equipment on three cores, the full inventory and the two moving battle labels. Add `--preview` to export the verified SFC and IPS in `build/preview-plus`. The [integration tests](../tests/test_plus.py) guard the generic reader, monitored storage, IPS reconstruction and equipment rendering.

For the individual checks, use `python3 -m tools.inventory_english --sweep` for 32 inventory pages and `python3 -m tools.map_windows` for [14 windows](map-windows.md). Run `python3 -m tools.popup_status` for the [controlled Blind, Confuse and Miss cases](popup-status.md).

Use `python3 -m tools.multibank_check --jobs 6` for the [52-event trial](multibank.md). This runs two CPU probes and 49 paired Mesen routes with isolated saves, including failed item grants and returns across banks. The [offline timing audit](dialogue-timing.md) checks the script bytes independently. Run `python3 -m tools.compatibility --jobs 6` for the [indexed preview matrix](compatibility.md), including the Snes9x tavern transition, 19 original-map lines and slot-one transfers.

Use `python3 -m tools.inventory_check` for the [three item fields](inventory.md) with a seeded inventory. Use `python3 -m tools.popup_oam` for the [hardware sprite trace](popup-oam.md). Both use Japanese Rev 1.

For the isolated prototypes, run `python3 -m tools.inventory_english`, then repeat with `--fallback`. Run `python3 -m tools.popup_english` for both sprite assignments and the animated lettering. Run `python3 -m tools.original_map` for the moving rooftop window. See [items](inventory.md), [battle graphics](popup-english.md) and [map setup](original-map.md) for scope.

## Dialogue after script calls

Use `python3 -m tools.post_combat` to exercise [the two post-battle replies](post-combat.md). The [gallery](../work/post-combat-review.html) compares the winning routes. The runner checks the battle results, action timeline, HP, window contents and exit frames. The two defeat controls must take the opposite branch. This is separate from the older direct flag tests below.

Run `python3 -m tools.after_call_check --jobs 7` with the private database, Japanese Rev 1 ROM and Mesen available. The [checker](../tools/after_call_check.py) runs ten temporary English images and nine Japanese recordings. The Japanese route through `636` continues into `637`, so the two comparisons use the same Japanese recording. Each English trial replaces a single event.

The [16 passages](after-call-routes.md) start from a room interaction. The checker verifies return state, drawing steps, window contents, waits and close frames against the [recorded results](../tests/mesen/after-call.json). It writes `results.json` in the new replay folder and updates the [comparison gallery](../work/after-call-review.html). Check the timed `A16` text in video memory because it crosses the test camera boundary. Natural routes, combat and original map placement still need separate checks.

Run `python3 -m unittest discover -s tests -p 'test_after_call*.py' -v` for the offline checks, including command boundaries, changed return state and passage coverage.

## Playable Bold font

Run `python3 -m tools.regression --bold --saves --references --font --relocation --battle --jobs 8` to include the two-event Bold reference, the original pilot and the separate scene references. This runs 304 sessions and 1,871 visual comparisons. For the two-event Bold image, `bold.pairs` covers 15 Mesen and 24 libretro sessions and `saves.bold` covers three writes and 27 fresh restarts. Use `--bold` alone for the Mesen subset and unit tests.

`--bold` includes `--combined`. The two builds use the same script addresses, inputs and draw schedule. Each has its own expected letter widths, mask indices and tile patterns. The runner checks the draw markers in compiled order, then compares every frame and the rest of the trace. It also checks the name lookup log byte for byte. [Bold references](../tests/mesen/bold.json) replace the expected hashes only for changed English text. All three libretro cores use the same full-frame references after color and resolution conversion. [Save references](../tests/mesen/savegame.json) keep separate prompt and choice hashes for the Bold build. Other screenshots and SRAM checks remain shared.

The [export tests](../tests/test_latest.py) pin both playable files and the integrated review cartridge. They compare the two scripts, name masks and glyphs against the selected design. The [business spacing test](business.md#english-spacing) covers the subset of company names that can be measured with the available alphabet. This test does not exercise a translated business interface.

## Experimental font placement

`--integrated` includes `--combined` and runs the [relocated font and event directory together](integrated.md). It adds the same 15 Mesen pairs, 24 core pairs and 30 save sessions as the directory trial, plus two CPU sweeps under `integrated.sweeps`. Including `--directory` also compares both sets of lookup logs byte for byte. After a successful combined run, use `python3 -m tools.font_slots "<run directory>"` to exercise all 128 font slots. Those two extra Mesen replays and 30 visual comparisons are counted separately.

`--directory` includes `--combined`. The [table selector](selector.md) adds two exhaustive CPU tests covering every event number with the two pilot entries and 593 synthetic entries. These tests appear under `directory.sweeps` outside the gameplay case count. It also adds 15 paired Mesen replays, 24 more on the three cores with `--cores`, and 30 save sessions with `--saves`. See `directory.pairs` and `saves.directory`. Running both trials in one command compares each separately with the original combined image.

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


Run `python3 -m tools.sinon_check --jobs 6` to compare all 94 instructions of [the Sinon tavern](tavern.md) across six paired routes and regenerate the [captioned gallery](../work/sinon.html). All tavern scenarios also check the `sinon/` captures against [the Japanese reference masks](../tests/mesen/sinon.json). These checks have their own counts separate from the original three frames per route.

The six tavern replays each check Julian’s request, Thomas’s answer and a later conversation. They compare white lettering and pale yellow window outlines across the full frame. This retains the speaker tails while excluding the moving background behind the translucent boxes. The trace independently checks names, flags and branch destinations.

For Tomahawk the test checks opaque battle menu pixels against moving scenery, the cursor row whenever the glove is visible, target labels, the full call and damage frames, and the two-line help panel. The axe comparison checks the 133 colored pixels near the fairy in any of four quarter-turn orientations. Separate combat samples verify the selected target, the single WP spent and both enemies’ HP before and after the attack.

Business comparisons mask the blinking scroll arrow on the picker. During bidding they retain the top and bottom text panels. On the funding screen they retain the command text and the company list with its estimate. This keeps the moving background and coins out of the comparison. The isolated scenario and RAM checks are documented in [the replay notes](business.md).

## Local gallery

After a successful run with `--bold`, `--combined`, `--finale`, `--upper`, `--name-window`, `--storm`, `--first-line`, `--opening-relocation`, `--layout`, `--english`, `--font` or with both `--battle` and `--dialogue`, pass the run directory printed on the first line to `python3 -m tools.gallery`. The command rebuilds `work/screenshots.html` with embedded copies of the original PNGs and English captions. Include `--business` for six Japanese business screens or `--references` for those screens and the two fan patch comparisons. With `--english` the gallery includes eight comparisons between the Japanese and English cartridges. Add `--cores` for five moments shown on all four emulators. With `--saves` it shows a Japanese save being resumed on both cartridges. With `--bold` the combined scenes, save comparisons and four-emulator opening panels use the playable lettering. Earlier experiments retain their original fonts. With `--combined` the first section shows both translated scenes, and `--saves` adds comparisons from the combined save tests. With `--finale --cores` two sections compare both name paths on four emulators. The `--finale` section shows both closing pages and nine numbered comparisons with the original Japanese. With `--upper` five comparisons show Sarah’s question, Thomas’s answer and both name paths. With `--name-window` five comparisons cover Sarah’s name, the original name screen and the continuation. With `--storm` five comparisons cover Ellen’s two English pages and the later scenes. With `--first-line` the gallery includes five comparisons from Julian’s cartridge test. With `--layout` it includes ten Japanese and English comparisons from the seven opening windows. With `--opening-relocation` it shows 16 paired views of the opening, the two name sources and the neighboring routes. With `--font` it includes two separate preview comparisons and the width of each line. With `--relocation` it includes eight selectable relocation comparisons. With `--dialogue` alone it shows the original room, choices, outcomes and an isolated blocked case. Julian’s opening and one tavern frame per tested route follow. Keep it with the private test outputs.

## Font comparison

Run `python3 -m tools.font_review --jobs 8` after the normal database build to regenerate [work/font-review.html](../work/font-review.html). It embeds 52 original 256×224 Mesen captures. The browser changes the visible window and zoom. It never redraws the text. The [four alphabets](../tools/lettering.py) cover the 36 characters used by the pilot. D · Bold is the approved design for both resolutions. More characters still need to be drawn.

The [comparison builder](../tools/font_review.py) starts with the integrated image. For each face it repacks the opening and room lettering, widths, glyph masks and the two default name blocks. The pilot must repack byte for byte. The new shapes have their own pixel references derived from the source glyphs. Existing screenshots and reviewed hashes stay intact.

The 16 additional Mesen runs replay Julian, renamed Sarah, Wait and Continue preparations for each face. Each draw must match its expected width addresses, sequential mask reads and tile data. The trace comparison maps the variable-length lettering blocks by position in the draw sequence and checks each marker against the compiled bytes. It then compares every recorded frame and the remaining commands against the pilot. The comparison also checks both name logs byte for byte. The temporary run directory contains `results.json` with measured widths, checksums, hashes and read counts. These tests cover the pilot scenes on Mesen. The [playable build tests](#playable-bold-font) cover the chosen lettering on all four emulators.
