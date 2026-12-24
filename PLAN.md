# Romancing SaGa 3 — Super Famicom English translation

[Play Willow](docs/preview-willow.md) · [Interactive gallery](work/willow-preview.html) · [Boss names](docs/enemy-willow.md) · [Attack widths](docs/action-willow.md) · [Wider panel experiment](work/willow-widths.html) · [Victory messages](docs/reward-willow.md) · [Camp comparison](work/camp-willow-review.html) · [Expansion tests](docs/willow-expansion.md)

[Maple reference](docs/preview-maple.md) · [Interactive gallery](work/maple-preview.html) · [Name comparisons](work/maple-names.html) · [Doppelslasher](docs/battle-maple.md) · [Camp comparison](work/camp-maple-review.html) · [Expansion tests](docs/maple-expansion.md)

[Cedar reference](docs/preview-cedar.md) · [Interactive gallery](work/cedar-preview.html) · [Name entry](docs/creation-cedar.md) · [Sword commands](docs/battle-cedar.md) · [Boss targets](docs/target-cedar.md) · [Camp comparison](work/camp-cedar-review.html)

[Grove reference](docs/preview-grove.md) · [Interactive gallery](work/grove-preview.html) · [Character setup](docs/creation-grove.md) · [Battle names](docs/battle-grove.md) · [Camp comparison](work/camp-grove-review.html)

[Vale reference](docs/preview-vale.md) · [Interactive gallery](work/vale-preview.html) · [Martial arts and wards](work/tech-final.html) · [Character selection](docs/creation-vale.md) · [War camp](work/camp-vale-review.html) · [Storage](docs/skill-strips.md#vale-layout)

[Ridge reference](docs/preview-ridge.md) · [Interactive gallery](work/ridge-preview.html) · [Spears and bows](work/tech-next.html) · [War camp](work/camp-north-review.html) · [Menu storage](docs/skill-strips.md) · [Expanded event lookup](docs/event-direct.md)

[Summit reference](docs/preview-summit.md) · [Summit gallery](work/summit-preview.html) · [Club and shortsword skills](work/tech-more.html) · [Escort request](work/camp-request-review.html) · [Expanded event test](docs/event-bank.md) · [Harbor reference](docs/preview-harbor.md) · [Harbor gallery](work/harbor-preview.html) · [Three weapon groups](work/tech-list.html) · [Storage tests](docs/harbor-storage.md) · [Relay reference](docs/preview-relay.md) · [Relay gallery](work/relay-preview.html) · [All 42 spells](work/spell-list.html) · [Atlas reference](docs/preview-atlas.md) · [Field reference](docs/preview-field.md) · [Field captures](work/field-preview.html) · [Roster reference](docs/preview-roster.md) · [Names reference](docs/preview-names.md) · [Commands reference](docs/preview-commands.md) · [Try the English keyboard](docs/name-entry.md) · [Name spacing comparison](work/name-entry.html) · [Equipment stats](work/item-stats.html) · [Battle techniques](work/battle-techniques.html) · [War camp](work/camp-trial-review.html)

[Menus preview](docs/preview-menus.md) · [Shop transactions](work/shop-prompts.html) · [Battle weapons](work/battle-weapons.html) · [Keyboard trial](work/name-entry.html) · [Forest and war camp](work/field-dialogue-review.html)

[Expanded preview](docs/preview-expanded.md) · [Replies after combat](work/post-combat-review.html) · [New inventory](work/inventory-reviewed.html) · [Shop and battle fields](work/item-fields.html) · [Battle GIFs](work/battle-gifs.html) · [Evasion and status icons](work/popup-outcomes.html)

[Earlier combined preview](docs/preview-plus.md) · [Equipment and battle screenshots](work/preview-plus.html) · [All 255 items](work/inventory-sweep.html) · [Blind and Confuse](work/popup-status.html) · [14 original-map windows](work/map-windows-review.html)

[52-event dialogue preview](docs/compatibility.md) · [Original maps on three cores](work/compatibility.html) · [English battle labels](work/popup-english.html) · [English items](work/inventory-english.html) · [Rooftop](work/original-map-review.html) · [98 passages together](work/multibank-review.html) · [Inventory and equipment](work/inventory-review.html) · [Step through Miss and Stun](work/popup-oam.html) · [16 conversations after script calls](work/after-call-review.html) · [Miss and Stun in motion](work/popup-audit.html) · [29 longer passages](work/longer-review.html) · [Withdraw funds?](work/bank-review.html) · [The arrest and a changing name](work/extended-review.html) · [The Tornado](work/tornado-review.html) · [Battle and training menus](work/menu-review.html) · [The Eraticator](work/party-review.html) · [Voices in the dark](work/rescue-review.html) · [English after a nested call](work/return-review.html) · [Expanded Bold and company names](work/alphabet-review.html) · [The 2,000-aurum counteroffer](work/branch-review.html) · [Two voices and a nested call](work/linked-review.html) · [Castle window comparison](work/window-review.html) · [End of the tavern conversation](work/tavern-end.html) · [A ship from Yarmouth](work/ship.html) · [Kitchen invitation](work/kitchen.html) · [Julian and Thomas](work/exchange.html) · [English tavern arrival](work/arrival.html) · [Original tavern](work/sinon.html) · [Monika’s ride](work/monika-ride.html) · [Compare the four fonts](work/font-review.html) · [Play the private pilot](docs/playtest.md) · [ROM](build/latest-build/RS3-English-Pilot.sfc) · [IPS patch](build/latest-build/RS3-JP-v1.1-to-English-Pilot.ips)

## Goal

Make the original Japanese Super Famicom game fully playable in English on a Super Nintendo with an FXPak Pro and on the target emulators. Use the official English localization from the 2019 Steam remaster as the starting point for content shared with the SFC game. Preserve the SFC game’s mechanics, scenarios, audiovisual presentation and save behavior.

Cover all eight protagonists, optional quests, dialogue branches, endings, menus, battles, item and ability descriptions, shops, minigames, tutorials, credits and text embedded in graphics. Leave remaster-exclusive content such as the additional dungeon, new scenarios and New Game+ outside this translation.

**Status** — Milestone 2 is in progress. The [Willow preview](docs/preview-willow.md) adds Mikhail’s question, two attacking boss names, three action names and the victory messages seen in both recorded fights. The 52 relocated events include 115 translated passages beyond the pilot. Skills and Spells cover 176 skills, 42 spells and all 145 native help entries. The 4 MiB build retains 2,987 bytes in seven script gaps, with 67 bytes next to the camp. The separate [8 MiB trial](docs/willow-expansion.md) moves a complete 16-event pool and restores the arrest timing with direct lookup. See the [development history](DEVELOPMENT.md) for earlier work.

## Testing throughout the project

Follow the [FD2FSMB project](../shiren-fd2fsmb/DEVELOPMENT.md) by growing the suite with every change. Keep the Japanese reference, the expected English result and the evidence from the latest run separate. The [coverage matrix](docs/regression.md) tracks what each test actually proves.

- Before editing a feature, record how to reach it and what the original game does. Trace the relevant data and capture the screen.
- Add a failing case for each bug. When the English build changes the display, review the new pixels and independently check the game state, choices and effects against the original.
- For each release candidate, rebuild from pristine inputs, run the full matrix without skips, and keep a report with emulator versions, ROM hashes and reproducible failures. Record manual route checks, proofreading and hardware results separately.

## First decision — how much can we match reliably?

Use the Japanese text common to both releases to connect each SFC event to its official English counterpart. The [Steam release](https://store.steampowered.com/app/952540/Romancing_SaGa_3/) supports Japanese and English. The remaster embeds paired language columns in its event script. The remaining question is how much of the SFC script can be aligned reliably in context.

**Recommendation from the pilot** — Retain the remaster as the primary English source. The [feasibility report](docs/feasibility.md) lists the measured matches, adaptations, missing fields and remaining work. The name and choice checks still use separate scenes. Of 1,098 script passages modeled with single-byte English characters and known controls, 1,059 exceed their original spans. Check storage and layout independently.

**Next step** — Use the [menu storage experiment](docs/skill-strips.md) to make room for martial arts and wards. Check the Power Slash cost mark under normal play and extend the storage watches before reusing any gaps. Continue toward the start of the war camp conversation and the setup screens before character confirmation. Test additional event banks and physical hardware before changing the default cartridge layout.

## Milestones

### 1. Inventory the sources

- [x] Identify the clean, headerless Japanese SFC ROM revision and record its size and hashes. Choose one verified revision for the pilot. Check each additional revision independently.
- [ ] Locate a locally installed Steam copy and record the game version. The [Steam depot listing](https://steamdb.info/depot/952541/) lists `rs3_Data/StreamingAssets/data.bin`, `data.idx` and Unity assets. Inspect the file inventory before assuming where any text lives.
- [x] Read the archive and locate Japanese and English messages. The local Python reader handles this build directly. [RS.BIN.Tool](https://github.com/Ekey/RS.BIN.Tool) remains a fallback.
- [ ] Check samples against what the game displays.
- [x] Record extraction commands and asset versions. Keep pristine inputs read-only. Exclude ROMs, commercial assets, extracted scripts, saves and generated builds from version control.

### 2. Rebuild the Japanese SFC text without changes

- [x] Trace the player-name command and a full eight-byte name in event `846`. Verify both options and branch destinations in event `401`.
- [x] Check three flag values for NPC event `716` in the interpreter. Confirm the rendered text and corresponding remaster entries.
- [x] Trace a shared request, reply and diverging continuations in the Sinon tavern. Compare six route tags in both languages and verify two eight-character names.
- [ ] Revisit the event `716` NPC through ordinary gameplay. Still test a combined name and choice within one opening scene.

- [x] Trace Tomahawk from the SFC skill ID to the Japanese help record and remaster pair. Check targeting, WP and damage in combat.
- [x] Trace the Pidona Fisheries name, acquisition prompt, confirmation and funding action. Compare the two supplied fan ROMs in isolation.
- [ ] Trace dialogue, menus, battle messages and minigame rendering in Mesen. Identify the encoding, pointers, compression, bank boundaries, event commands and embedded graphics.
- [ ] Assign stable identifiers to source strings and record all references. Preserve shared fragments, overlapping ranges, names, variables, choices, pauses, line breaks and event branches.
- [x] Reassemble all 459 bytes of `846` from decoded records, rebuild both pointer words and check the party branches, movement, seven windows, name expansion and transfer to `848`.
- [x] Rebuild all 70 bytes of `401` and both pointer words. Verify the first visit, both blocked exits, both menu options and their destinations.
- [x] Trace the dialogue font, window dimensions and choice highlight in event `401`. Measure the official English and test the fit in emulator memory.
- [x] Test Japanese event relocation across banks. Compare `401` and both neighbors, audit every changed byte and preserve the original event tables.
- [x] Move Japanese event `846` within FC and compare all four party branches, both name paths, the original timing and the neighboring routes through `845` and `847`.
- [ ] Reinsert the unedited Japanese data and compare every byte with the input ROM. Keep this round trip as a regression test. Verify the pilot scenes in Mesen before replacing text.

### 3. Align the scripts and build a review list

- [ ] Pair remaster Japanese and English entries by verified keys or event context. Retain source references and the original text in the private work files.
- [ ] Match SFC Japanese to remaster Japanese. Use normalized copies for comparison and preserve the original control codes. Check speaker, route, event state, variables and surrounding lines before accepting a match.
- [ ] Separate unique matches, ambiguous matches, split or combined lines, SFC-only entries and remaster-only entries. Never select a repeated line by position alone.
- [x] Assess pilot coverage by category and count distinct event references. Flag source markers, overlapping choices and likely storage overruns.
- [ ] Manually review uncertain pairs, translate uncovered SFC content and document terminology and abbreviations. Keep gameplay values consistent with the original ROM.

### 4. Build an English hardware pilot

- [x] Run the first cartridge-driven English menu in `401` with the original prompt timing and both continuations. Compare with the isolated font preview.
- [x] Measure the seven opening windows and preview English wrapping, page breaks, the default and eight-byte names. Estimate the expanded script and alphabet sizes.
- [x] Draw Julian’s first English sentence from the cartridge. Verify all 108 tiles, the pause, the six later Japanese windows, both name sources and the neighboring routes.
- [x] Display both pages of Ellen’s storm speech. Test delayed input, the second page while Sarah speaks, name substitution in the later Japanese line and the four tavern routes.
- [x] Move the live name command into the fifth English window. Verify the table and player sources, both pages, the upper window, the return address and later branches.
- [x] Print Sarah’s question and Thomas’s reply above the lower dialogue. Verify both simultaneous windows, automatic wrapping, both name pages and all 50 original dispatch frames.
- [x] Finish the seven speeches of `846` in English. Verify the original laughter placement and tails, the line about the rain, all nine pauses and the four tavern routes.
- [x] Verify all nine opening pages, both name paths and the following scene on bsnes, bsnes2014 Accuracy and Snes9x.
- [x] Combine the room and opening tests in [one cartridge](docs/combined.md). Compare both routes, adjacent events, all three libretro cores and save compatibility with the original builds.
- [x] Export the [playable pilot and IPS](docs/playtest.md). [Measure candidate space](docs/storage.md) and compare an experimental 128-slot font layout with the playable cartridge.
- [x] Route the two translated events through a [table](docs/selector.md). Verify all 3,072 event lookups, repeat the paired replays and check save compatibility.
- [x] Run the [event table and relocated font together](docs/integrated.md). Compare with the playable pilot and test all 128 slots.
- [x] Capture four original font designs in both scenes at native resolution. Check timing, tile patterns, both name paths and both choices in Mesen. Provide an [enlarged comparison](work/font-review.html).
- [x] Select one font with Joey. Use Bold at its original width and verify pixels, line widths, core compatibility and saves for the [playable build](docs/playtest.md).
- [x] Add [Monika’s ride](docs/ride.md) to the integrated Bold cartridge. Check the automatic close, all six routes and both destinations.
- [x] Rebuild all 567 bytes of [Sinon event `84A`](docs/tavern.md), align the Steam speeches and test both exits on six routes against the three-event pilot.
- [x] Translate [the two arrival windows](docs/arrival.md) with the original timing. Test on four emulators and verify the handoff to the name branch.
- [x] Translate [Julian’s request and Thomas’s reply](docs/exchange.md). Verify the nickname, default and eight-character names, overlapping windows and both exits on six routes.
- [x] Translate [the kitchen invitation](docs/kitchen.md). Check Sarah’s name, three actor turns, both pauses, the moving window and both event transfers.
- [x] Translate [the ship news and Ellen’s reply](docs/ship.md). Check both place names, Ellen’s custom name, both overlapping windows and the scroll into Japanese.
- [x] Finish [Julian’s invitation and Ellen’s answer](docs/tavern-end.md). Check all five pauses, Loanne, both Julian names and the transfer to the next scene.
- [x] [Measure 547 candidate passages](docs/batch.md) in two window sizes. Verify the packed rows against the playable Bold font.
- [x] Detect window dimensions for the first 130 matched passages, compile nine event copies offline and compare [a castle speech](work/window-review.html) on both routes in Mesen.
- [x] Follow nested calls and inherited windows. Verify [both returns and a two-speech English event](docs/batch.md#linked-events) in Mesen.
- [x] Decode [inline branches](docs/batch.md#inline-branches) for the 44 blocked events. Test both flag paths and both menu outcomes and preserve the targets during compilation.
- [x] Expand [Bold](docs/batch.md#expanded-bold) for all 547 matched passages. Check all 86 characters and a timed wide speech in Mesen. Measure all 159 aligned company names.
- [x] Compile [19 passages after calls](docs/batch.md#english-after-a-call) in 12 isolated trials. Verify both Grail paths, two Robin passages and live Japanese names in Mesen.
- [x] Decode the transition and indirect glyph read in [the rescue scene](docs/batch.md#voices-in-the-dark). Test all five eligible passages across both paths and verify the single-row window.
- [x] Decode [inventory checks and equipment transfers](docs/batch.md#items-and-equipment). Check all four events and both reward paths in Mesen.
- [x] Decode [six events with dialogue choices](docs/batch.md#dialogue-choices). Check all eight battle and training selections in Japanese and English.
- [x] Check window clears and all three outcomes of the last item grant in [the Tornado scenes](docs/batch.md#the-tornado). Verify two English replies.
- [x] Check [the arrest and a changing name](docs/batch.md#the-arrest-and-a-changing-name), including storage, a nested addition and a name drawn from RAM or ROM.
- [x] Decode the [bank and ending](docs/batch.md#bank-and-ending). Check both bank choices, wallet limits and the timed 12-row window with two live names.
- [x] Compile [29 longer passages](docs/batch.md#longer-dialogue) without shortening the Steam text. Compare their window contents and close frames in 21 events.
- [x] Verify the [16 remaining passages after calls](docs/after-call-routes.md) in paired Mesen replays.
- [x] Measure [item names in Bold](docs/item-fit.md) and check [Miss and Stun](docs/popup-audit.md) in the recorded battle frames.
- [x] Check the moving `A16` window on the [original rooftop](docs/original-map.md) and 19 controller-reached lines on three cores.
- [x] Check the four remaining placements and ten adjacent windows on [their original maps](docs/map-windows.md) with assisted entrances.
- [x] Reach both [post-battle replies](docs/post-combat.md) through the combat engine with a test loadout. Verify defeat skips each line.
- [ ] Confirm the Faros door trigger through normal travel and repeat the boss scenes with a normally trained party.
- [x] Combine the pilot and 98 additional passages in [one experimental cartridge](docs/multibank.md). Check all event destinations, marker addresses and six direct transfers between the new scripts.
- [x] Measure [three high-resolution item fields](docs/inventory.md) and collect [sprite data every frame](docs/popup-oam.md) during Miss and Stun.
- [x] Verify [opening storage reads, pilot routes and slot-one compatibility](docs/compatibility.md) on the 52-event preview. Fix the Snes9x tavern transition.
- [x] Prototype [12 English item names](docs/inventory.md#english-names-and-japanese-fallback) and [Miss and Stun](docs/popup-english.md) on isolated images.
- [x] Verify all [241 agreed item names](docs/inventory.md#replay-coverage), 14 Japanese fallbacks and the empty-slot convention. Recheck equipment on three cores.
- [x] Combine the 52 events, item labels and MISS and STUN in a [separate preview](docs/preview-plus.md). Recheck original routes, storage accesses and saves.
- [x] Trace [Blind and level-one confusion](docs/popup-status.md) in controlled battles and demonstrate BLIND in a test image.
- [x] Review the last 14 inventory rows, keeping SFC placeholders intact. Check the [buy list, sell list and offer](work/item-fields.html) in an assisted shop visit.
- [x] Test successful Feint evasion, learning and confusion levels 1–3. Record [icons and animation](work/popup-outcomes.html) separately from words.
- [x] Test the 255 inventory labels and all three moving battle words in the [expanded preview](docs/preview-expanded.md).
- [x] Widen the Longsword panel and verify the [first three battle weapon names](docs/battle-weapons.md), including slot FF. Repeat Tomahawk and both assisted boss victories.
- [x] Test [shop choices, purchases, sales, cancellation and insufficient funds](docs/preview-menus.md) in the combined build.
- [x] Prototype [English name entry](docs/name-entry.md) with 52 letters, an eight-byte limit, player name substitution and an independent Snes9x restart.
- [x] Verify six translated [camp passages](work/field-dialogue-review.html) across three Snes9x routes from power-on, with ordinary input through the woods and Garuda.
- [x] Test proportional [player names in dialogue](docs/name-entry.md), including the following comma and a name restored from a Snes9x save in Mesen.
- [x] Translate the [first four techniques and Hunting Bow](docs/battle-techniques.md). Check the 18 command rows through a second turn.
- [x] Select all 255 inventory entries and verify the [English stat fields](docs/preview-commands.md#item-stats) in equipment, shops and inventory.
- [x] Verify [line 61099](docs/camp-trial.md), the window clear and the following live name on three controller routes.
- [x] Check the [party status fields](docs/status-panel.md), [Squall](docs/spell-menu.md), [94 location names and a real forest save](docs/preview-atlas.md) and [the escort request](docs/camp-continued.md) on Atlas.
- [x] Remove the [Japanese flash](docs/preview-relay.md#removing-the-japanese-flash) across six character switches, retain the startup profile timing and verify Khalid’s forest exit.
- [x] Test [character confirmation](docs/creation-labels.md) for all eight heroes, [all 42 spell descriptions](docs/spell-list.md) and the [camp greeting](docs/camp-advance.md) with a live name.
- [x] Verify [all eight confirmation names](docs/creation-profile.md), [three weapon groups](docs/tech-list.md) and the [Podorui exchange](docs/camp-podorui.md) in Harbor.
- [x] Compare [compression and directory expansion](docs/harbor-storage.md) in temporary images. Keep the hardware and full event tests open.
- [x] Execute [two events in an added bank](docs/event-bank.md) and verify all English markers, nested returns, timing and save behavior on the test routes.
- [x] Verify the [confirmation profile](docs/creation-stats.md), [clubs and shortswords](docs/tech-more.md) and [Monika’s escort request](docs/camp-request.md) in Summit.
- [x] Verify [nine detail headings](docs/tech-heading.md), [spears and bows](docs/tech-next.md), [lower profile labels](docs/creation-lower.md) and [Mikhail’s warning](docs/camp-north.md) in Ridge.
- [x] Test [direct event lookup](docs/event-direct.md) with every slot occupied and the existing two expanded events.
- [x] Add the [two rosters](docs/creation-vale.md), [martial arts and wards](docs/tech-final.md) and [Monika’s introduction](docs/camp-vale.md) in Vale. Use the [shared Skills reader](docs/skill-strips.md#vale-layout) and reserve both startup reads.
- [x] Translate [roster headings and prompts](docs/creation-brook.md), [Monika’s warning](docs/camp-brook.md) and [five attack announcements](docs/battle-brook.md) in Brook.
- [x] Check the [default battle names](docs/battle-grove.md), [Lobo and Faye](docs/target-grove.md), [character setup choices](docs/creation-grove.md) and [Mikhail’s complete reply](docs/camp-grove.md) in Grove.
- [x] Check [keyboard defaults and letter spacing](docs/creation-cedar.md), [Mikhail’s reward](docs/camp-cedar.md), [two sword commands](docs/battle-cedar.md) and [two boss targets](docs/target-cedar.md) in Cedar.
- [x] Check [proportional names](docs/creation-maple.md), [Monika’s answer](docs/camp-maple.md) and [Doppelslasher](docs/battle-maple.md) in Maple. Compare the 16-event [expanded pool](docs/maple-expansion.md) with the 4 MiB build.
- [x] Translate [Mikhail’s question](docs/camp-willow.md) at line 60972. Check both pauses, edited names and the overlap with Monika’s answer.
- [x] Verify the two [attacker names](docs/enemy-willow.md), [three actions](docs/action-willow.md) and [WP and reward messages](docs/reward-willow.md) on both solo Katarina routes.
- [x] Restore [arrest timing with direct lookup](docs/willow-expansion.md) in the separate expanded build. Recheck the 16 moved events and a fully populated directory.
- [ ] Widen the panels for [five remaining actions](work/willow-preview.html#next). Verify both alignments and additional party positions.
- [ ] Make room for Mikhail’s warning and departure instructions on line 61003. Preserve Monika’s name and the original pauses.
- [ ] Extend the reward tests to other items, full inventories, MP gains and other formations. Check the singular form if an award of one aurum occurs.
- [ ] Check remaining [battle feedback](docs/battle-graphics.md) and translate command, targeting and help text. Verify the varying panel widths and the separate treatment of slot FF.
- [ ] Measure available ROM space, font tiles and rendering time. Prototype a variable-width dialogue font, compact menu text and English name entry. Size windows using rendered pixels and the longest legal substitutions.
- [ ] Relocate or compress text where needed. Validate pointers, control sequences, choices, page breaks, dynamic numbers, equipment names and battle text. Preserve event timing and save integrity.
- [x] Check Japanese and temporary English cold boots with FF, 00, 60 and seeded mixed SRAM on all three libretro cores. Replay both English choices from power-on with FF SRAM.
- [x] Test a genuine save, restart and reload after Prepare. Check both cartridges and all nine Japanese-to-English core pairs.
- [ ] Render the remaining pilot scenes, review the screenshots and test saves during later progression.
- [ ] Bundle the first SNES and FXPak Pro check around English display, choices, battle, the business interface and save persistence. Resolve hardware failures before bulk insertion.

### 5. Complete and test the translation

- [ ] Maintain a coverage matrix for the eight openings, shared and protagonist-specific events, party-dependent dialogue, optional quests, alternate outcomes and endings. Track which cases were seen in play.
- [ ] Cover menus, status, inventory, equipment, techniques, spells, formations, shops, combat, trading and business, army battles, system prompts, title graphics and credits.
- [ ] Run automated checks for missing strings, unintended Japanese text, broken references, control-code mismatches and overflow. Review rendered screens and proofread each route in context.
- [ ] Use Mesen for repeatable gameplay tests. Check boot, rendering and save compatibility in bsnes, bsnes 2014 Accuracy and Snes9x. Require an owner-confirmed full FXPak Pro playthrough and representative checks of other routes before release.

## Delivery

Run `python3 -B -m tools.willow_preview --preview` to verify and refresh the current private Willow ROM and IPS under `build/latest-build/`. The older `python3 -m tools.build --latest` command refreshes the four-event pilot. The [playtest guide](docs/playtest.md) covers the two routes, required source revision and hashes. The [exporter](tools/latest.py) verifies that applying the patch to the original recreates the tested image. Keep official scripts out of public artifacts. Review redistribution permissions before publishing any patch containing commercial text. Include build instructions, supported hashes, credits, test results and known limitations. Never distribute a ROM.

## Technical references

- [Mana Sword’s English SFC project](https://retro-replay.com/romhacking/translations/romancing-saga-3-english-translations-416/) documents an earlier translation and limitations worth retesting.
- [Magno’s Spanish SFC project](https://magno.romhackhispano.org/rsaga3.html) documents script extraction, event commands, variable-width text and a working business minigame.
- [Shiren development notes](../shiren-fd2fsmb/DEVELOPMENT.md) provide examples of byte-exact reinsertion, isolated save tests and visual regression checks. Verify SaGa’s formats and hardware behavior independently.
