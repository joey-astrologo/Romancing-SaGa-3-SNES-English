# Romancing SaGa 3 — Super Famicom English translation

[Compare the four fonts](work/font-review.html) · [Play the private pilot](docs/playtest.md) · [ROM](build/latest-build/RS3-English-Pilot.sfc) · [IPS patch](build/latest-build/RS3-JP-v1.1-to-English-Pilot.ips)

## Goal

Make the original Japanese Super Famicom game fully playable in English on a Super Nintendo with an FXPak Pro and on the target emulators. Use the official English localization from the 2019 Steam remaster as the starting point for content shared with the SFC game. Preserve the SFC game’s mechanics, scenarios, audiovisual presentation and save behavior.

Cover all eight protagonists, optional quests, dialogue branches, endings, menus, battles, item and ability descriptions, shops, minigames, tutorials, credits and text embedded in graphics. Leave remaster-exclusive content such as the additional dungeon, new scenarios and New Game+ outside this translation.

**Status** — Milestone 2 is in progress. The [combined cartridge pilot](docs/combined.md) runs Julian’s opening and Katarina’s room choice on one image, with a shared 36-character font. The separate builds remain regression references. The [event table experiment](docs/selector.md) checks all 3,072 event numbers against the original pointer tables. The [integrated trial](docs/integrated.md) runs that table and the relocated font together. The current lettering awaits visual review. The [pilot assessment](docs/feasibility.md) finds 1,182 unique matches with an English lead across 619 SFC events. The raw byte search finds 1,666 across 1,100 events. [Julian’s opening](docs/opening.md) and [Katarina’s room choice](docs/dialogue.md#the-choice-in-monikas-room) both rebuild byte for byte. The [relocation trial](docs/relocation.md) runs the Japanese choice from another bank in a temporary Mesen image. The [opening relocation](docs/opening-relocation.md) checks Japanese event `846` at a new address in FC through nine paired runs. The [opening layout study](docs/opening-layout.md) previews the seven English windows in Mesen memory. The [opening cartridge](docs/finale.md) draws all seven speeches of event `846` in English across nine pages on [four emulators](docs/opening-cores.md), including [overlapping windows](docs/upper.md) and [Sarah’s live name](docs/name-window.md). Reconstruction of the wider ROM remains partial. Automated checks cover startup, all eight protagonist selections through their first event, [opening dialogue and choices](docs/dialogue.md), [six tavern routes](docs/tavern.md), three isolated NPC states, [two battle labels](docs/battle-graphics.md), [Tomahawk in combat and the menu](docs/skill-help.md) and [the first Pidona bid](docs/business.md). The [temporary English cartridge](docs/english-cartridge.md) draws the prompt and both choices in Mesen and matches the [font preview](docs/dialogue-font.md). The [compatibility suite](docs/english-cores.md) checks English startup and both choices on bsnes, bsnes2014 Accuracy and Snes9x. The [save suite](docs/savegame.md) checks slot one after Prepare, including Japanese and combined saves in both directions across those three cores. Complete routes and hardware checks remain open. See [development notes](DEVELOPMENT.md).

## Testing throughout the project

Follow the [FD2FSMB project](../shiren-fd2fsmb/DEVELOPMENT.md) by growing the suite with every change. Keep the Japanese reference, the expected English result and the evidence from the latest run separate. The [coverage matrix](docs/regression.md) tracks what each test actually proves.

- Before editing a feature, record how to reach it and what the original game does. Trace the relevant data and capture the screen.
- Add a failing case for each bug. When the English build changes the display, review the new pixels and independently check the game state, choices and effects against the original.
- For each release candidate, rebuild from pristine inputs, run the full matrix without skips, and keep a report with emulator versions, ROM hashes and reproducible failures. Record manual route checks, proofreading and hardware results separately.

## First decision — how much can we match reliably?

Use the Japanese text common to both releases to connect each SFC event to its official English counterpart. The [Steam release](https://store.steampowered.com/app/952540/Romancing_SaGa_3/) supports Japanese and English. The remaster embeds paired language columns in its event script. The remaining question is how much of the SFC script can be aligned reliably in context.

**Recommendation from the pilot** — Retain the remaster as the primary English source. The [feasibility report](docs/feasibility.md) lists the measured matches, adaptations, missing fields and remaining work. The name and choice checks still use separate scenes. Of 1,098 script passages modeled with single-byte English characters and known controls, 1,059 exceed their original spans. Check storage and layout independently.

**Next step** — Choose a direction from the [font review](work/font-review.html). Check the letter shapes in “little puppies”, the punctuation, both highlighted choices and the two name paths. Revise the selected letters and verify the layout across the emulators before updating the playable pilot. Then use the [integrated cartridge](docs/integrated.md) for a third translated event. English name entry remains open.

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
- [ ] Review the lettering with Joey. Incorporate feedback and repeat pixel, line width, cross-core and save tests before changing the export.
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

Run `python3 -m tools.build --latest` to refresh the private combined ROM and IPS under `build/latest-build/`. The [playtest guide](docs/playtest.md) covers the two routes, required source revision and hashes. The [exporter](tools/latest.py) verifies that applying the patch to the original recreates the tested image. Keep official scripts out of public artifacts. Review redistribution permissions before publishing any patch containing commercial text. Include build instructions, supported hashes, credits, test results and known limitations. Never distribute a ROM.

## Technical references

- [Mana Sword’s English SFC project](https://retro-replay.com/romhacking/translations/romancing-saga-3-english-translations-416/) documents an earlier translation and limitations worth retesting.
- [Magno’s Spanish SFC project](https://magno.romhackhispano.org/rsaga3.html) documents script extraction, event commands, variable-width text and a working business minigame.
- [Shiren development notes](../shiren-fd2fsmb/DEVELOPMENT.md) provide examples of byte-exact reinsertion, isolated save tests and visual regression checks. Verify SaGa’s formats and hardware behavior independently.
