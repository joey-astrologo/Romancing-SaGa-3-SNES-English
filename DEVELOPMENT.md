# Romancing SaGa 3 translation development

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
