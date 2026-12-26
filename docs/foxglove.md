# Where is Gon?

[Compare the two cartridges](../work/foxglove/paired/index.html) · [Read the results](../work/foxglove/paired/results.json)

Thomas walks into Muse’s house on his original controller route. The children interrupt his account, Thomas volunteers and Charl joins him. The camera follows Gon into the Archfiend Palace. The trial ends after control returns. Later play inside the palace has separate coverage.

The four scripts add **13 visible Steam records** and keep two earlier English records, 66873 and 66879. The interrupted cry and the closing narration use the original separate waits 66867 and 66954. Those waits add no displayed text.

| Event | Steam records | Bank 4F start and limit | New marks |
| --- | --- | --- | ---: |
| 554 | 66819, 66835, 66840, 66847, 66852, 66863, 66867, 66873, 66879, 66902, 66910, 66932, 66949, 66954 | 9008–94F4 | 219 |
| 54F | 66505, all eight offers | 9818–998A | 63 |
| 550 | 66544, all eight full-party offers | A5B0–AA8B | 242 |
| 551 | 66637 | 8F58–8F85 | 4 |

The build checks the Japanese against the cartridge and the English against the remaster. For 66949 the Steam layout adds a newline where the SFC wraps. For 66505 and 66544 the Japanese relies on B76, BE5, BE6 and BE7. The check expands their pronoun, honorific and verb choices for each speaker. The replacement keeps the party condition and uses the same A9 voice flag. The helpers themselves are unchanged. Their event IDs and nested cursors therefore stop appearing during the two English offers.

The first alarm keeps its two stops. The original scroll and the new page break differ visually. Both preserve the whole speech. The full-party reply retains its two native pauses, split between sentences. For 66873 the question “Where's Gon?” stays on one row to keep the beginning of the question visible. The two narration windows retain the original top positioning and show three and four rows respectively. Two no-op dispatches after 66863 and five after 66879 preserve the child’s entrance and the handoff.

## Proof

Anemone `b23a108e345b3c130f002abeafced23eac9b0f2ffb73d6f896ba95a59c440be1` and the independent trial `5f79af5574e86449f87535e6cae567b24ee3441be07ba3817dbcfd2b9a154b41` share an input tape. The old 44:729A script remains in the ROM. Only the four selectors, new scripts and their bitmap bytes change.

* Two cold Snes9x runs use identical buttons for 150,155 frames. Both enter 554 at tick 146,126, call 54F at 147,226 and 551 at 148,330. Charl joins via B39, B3A and B3B. At tick 149,950 control returns on map 011. The pair settles at (256, 240) with two members, 2,620 aurums and RNG 177.
* A checkpoint at 146,100 supports the same run with a 150-frame longer wait, seven alternate voices, and all eight voices with six party members. The voice cases overwrite F4BE. The full-party fixtures also fill five empty member IDs and change F319. They test the message and branch only. They do not prove seven independent journeys. All six members remain when Charl stays behind. Control returns at 150,170 following the extra native page.
* Across the 17 pairs, 216,945 ticks match for position, map, control, RNG, clock, money and the F000–F4FF digest. All 280 English panels match the expected Bold pixels exactly. Each sampled page stays at its wait until the scripted press and advances after the controller poll. Every one of the 528 new marks runs in at least one scene.
* Mesen checks all 3,072 selectors, 74,184 cursor cases and 276 name-reader branches. The 4F bitmap contains 888 marks including the previous 360.

The earlier conversation is separate. On the cold route, 54E’s active bank 43 script calls 552, so the event variable stays at 552 while 43:6607, 6802, 68A4 and 699F read the player’s name. The first visits are at ticks 139,973, 142,163, 143,056 and 144,369. These four live operands and the alternate 553 follow-up need independent coverage. The 33=C branch skips 553 during the Thomas route.

## Repeat

Use `python3 -B -m unittest tests.test_foxglove` to verify the saved evidence. To record again, run the following once into a fresh directory in the project.

```python
from tools import foxglove_check as c
b = c.g.a.read()
trial = c.g.combined(b)
out = c.g.ROOT / 'rerun'
c.u.paired(out, b, trial)
c.record_probes(out)
print(c.verify(out), c.probes(out))
(out / 'index.html').write_text(c.gallery(out))
```

The continuation checkpoint is `work/foxglove/paired/walk/trial/s150060.bin`, with its WRAM copy beside it and tape at `work/foxglove/paired/walk/trial.keys`. Use each cartridge’s own checkpoint when comparing downstream play.

## Later study on Nigella

[Visitors at Muse’s house](../work/foxglove/visitors/index.html) · [Seven residents of Pidona](../work/foxglove/residents/index.html)

### The alternate door branch

The 553 trial on Nigella is `5e96228c4e2eac3f76905b314c8c2cd63da550a5cced1e771885c6d7e9528f2a`. It uses 4F:F5A8–FB6A and 256 new marks. It adds four visible Steam records. The question 66671 reads the real name, including the title and comma for Mikhail and Monika. The apology 66722 keeps each of the seven Steam voices. Julian needs one page, Khalid three and the others two. Sarah’s first sentence uses the game’s wide window to keep the word breaks within bounds. Thomas’s answer 66775 and Muse’s invitation 66787 retain their original pauses. The 553 caller has no Thomas voice in these two Steam variant lists. The ordinary Thomas route skips the exchange.

The original controller checkpoint at 139,572 supplies the approach on both sides. A bypass check confirms Thomas’s whole trace through 150,154 stays identical. The other 13 checks set the lead, live name, speaker and story flags at 139,940. They cover all seven roles plus I and WWWWWWWW in the three forms of address. They establish script behavior on the correct map. They do not establish seven independent walks. Six roles need one or two additional A presses during the apology. Both versions take the original button at 140,400, add Thomas, enter 554 at 141,220 and add Charl before the palace. Control returns at 145,110. All 85,242 sampled ticks match on gameplay and all 76 English panels match the font.

### Ordinary town dialogue

The next candidate, `212e24b1148bffa23b6f6d3385414e30a1f668e88ea9b5b99ef8f62ca8924363`, adds 272 more marks over the 553 study. The scripts occupy three guarded portions of 4F starting at 9A50, E450 and EC30. Their matching bitmap bytes are written independently. Both reader tests exercise 3,072 selectors, 74,184 cursor cases and 276 name tests. This second test includes all 528 additional marks.

| Event | Steam | Map | Subject | Start | Control back |
| --- | ---: | --- | --- | ---: | ---: |
| 541 | 65840 | 2EB | Maximus | 26,702 | 26,916 |
| 540 | 65831 | 005 | Shipping | 27,645 | 27,869 |
| 53C | 65795 | 2E9 | Ryblov | 27,292 | 27,471 |
| 53A | 65763 | 2E9 | Death Eclipse | 27,572 | 28,009 |
| 53E | 65813 | 300 | Royal Ring | 28,119 | 28,309 |
| 53B | 65779 | 300 | Great Arch | 28,888 | 29,279 |
| 53D | 65804 | 300 | Marquis of Loanne | 29,562 | 29,926 |

A cold Katarina crossing and five more walks from a tick 26,300 street checkpoint cover all seven speakers without changing actors or game state. All 37,674 ticks match in both cartridges for movement, party, money, clock, RNG and control. The Great Arch speech uses the wider native box. The marquis description keeps the Steam pause via an extra A press at 29,710. The last screenshots are identical for all six routes. All ten English panels match the expected pixels.

Run `python3 -B -m unittest tests.test_foxglove_follow` for both studies. The two modules `tools.foxglove_follow_check` and `tools.foxglove_town_check` each expose `verify()`, `probes()` and `gallery()`. Use `c.u.paired(root, control, trial)` and `c.verify(root, control=control, image=trial)` to repeat a paired study with compatible images. The visitors check uses the Nigella checkpoint. The residents check records a cold run with a new checkpoint per image.

## A Pidona artisan and Thomas

[Paired screenshots](../work/foxglove/craft/paired/index.html) · [Recorded counts](../work/foxglove/craft/paired/results.json)

This separate study starts with Nigella and the Cosmos reader installed on both cartridges. Its control is `41cdf03683157697fc69aacebfa0dae85fcab21df3ceb0fd9f033715b38cf8bd` and its trial is `75f788e9c22a5e419490b5d35b191a1900f0c38c5a15bef7746c93603422985e`. The six scripts add nine Steam records. Each voice was matched against the original Japanese bytes, including the B87, B88, BAE and BAF word choices. Thomas’s implicit wrap in 65183 and the three implicit end waits are accounted for separately.

| Event | Steam | Scene | Evidence |
| --- | --- | --- | --- |
| 521 | 65054, 65069, 65157 | Theft and murder at the workshop, the group’s appeal and the artisan’s reply | Controller walk for the first speech, assisted quest state for all eight replies |
| 522 | 65183 | Thomas asks the others to look around | Four ordinary voices via assisted lead changes |
| 523 | 65205, 65207 | Party menu | Both selections and a full party |
| 524 | 65228 | Familiar greeting | Julian and an eight-letter edited name |
| 525 | 65237 | Formal greeting | Lord Mikhail, Lady Monika, Katarina and long and short edited names |
| 526 | 65259 | Business for Thomas’s grandfather | Controller walk for Katarina and assisted Mikhail and Monika |

Both cartridges run from power-on through Myules and the crossing with Tatyana. The first walk on map 300 reaches the artisan at 28,382 and releases control at 28,706. A second route from the same street checkpoint at 26,300 reaches Thomas on 2ED at 28,685 and releases control at 29,009. Neither route changes game state outside controller inputs. The other 23 comparisons set flags, speaker or party at the original approach checkpoints. The eight artisan replies select the voice only. They do not replace the lead actor. Those replies continue through the existing Japanese A71 and A73 assignment screens, which are byte-identical in both recordings, and transfer to map 307 at the original time. The party scenes cover Thomas joining as member three, declining with two and declining to show a choice when six slots are occupied.

The 522 and 526 paths delay the quest flag update to the original tick using skipped bytes. An earlier draft advanced it by up to 14 ticks. Mikhail’s English 526 uses the first advance at 28,833 instead of 28,843. All other pairs have identical inputs. The comparison checks every tick for map, coordinates, control, RNG, clock, funds and party memory. The native Japanese helpers and name reads account for the permitted event ID and call-depth differences. All 50,111 paired ticks pass. The 77 translated panels match the Bold pixels, including carried text above the new lines, punctuation, both choice colors, eight W letters and I. The live name remains in Katarina’s second 65259 page. Mikhail and Monika follow the corresponding Steam sentences without a name.

The guarded edits affect six directory entries at 41:19A5–19C2, 3,019 bytes at 75:9828–A3F2 and 378 bytes of upper bitmap at 71:B015–B18E. The lower pool stays intact. The reader test covers all 3,072 selectors and 74,184 probes. The paired visits independently reach all 531 marked blocks.

Run `python3 -B -m unittest tests.test_foxglove_craft` to recheck the retained evidence. For fresh pairs in an empty directory, import `tools.foxglove_craft_check as c` and call `c.u.paired(root, control, trial)`, `c.verify(root, control=control, image=trial)` and `c.gallery(root)`. The isolated image is `c.t.build(c.t.parent())`. Use `c.probes(root, record=True)` for its selector sweep.

### Flax combination

[Flax workshop captures](../work/flax/644a4cda/workshop/index.html) use Lavatera `41ea470e` as the control and Flax `644a4cda` as the trial. The comparison checks the original mirrored map bytes on the exact Lavatera image. Each route uses a checkpoint from its own cartridge. This repeated the 25 pairs with all 77 English panels matching. Use the `workshop` folder for this check. The earlier `craft` experiment stopped the hiring route four ticks short of the release of control at 29,764.

## Workshop job selection

[Weapons, armor and both capacity replies](../work/foxglove/orders/timed/index.html) · [Test counts](../work/foxglove/orders/timed/results.json)

The independent Flax follow-up is `296d78e364dba1fdc6bc4a6919e773985c58df3fb722e01861a27f97957c8209`. Shared A71 now uses Steam 27393, 27395 and 27405. The weapon reply A73 uses 27432. If the requested team already has four workers, A72 and A74 explain why the artisan takes the other job. Both keep the Steam sentence break in 27416 and 27443. The matching labels beside the workshop itself are separate Steam records and script bytes.

Only the 521 handoff was played. Four other native callers, 02E, 710, 723 and 730, have the same guarded flag change followed by the A71 tail call. The unused entries 731–736 at the end of 730 are empty. The regular power-on approach matches Flax throughout. The eight assisted visits resume their own tick 28,364 checkpoint and set the quest flag before speaking. They cover both jobs, both capacity redirects and the same four choices with 90 extra ticks at each pause. In every case the new and original versions have the same gameplay trace and final screenshot.

The first reflow opened the menu four frames early. Four skipped commands now restore the selection frame to 29,489. The weapon reply and armor-full explanation have their original wait timing. The armor reply and weapons-full explanation reach the wait one and two ticks later, respectively. These input schedules advance after the text is visible. They return control at 29,764 or 29,944 and assign the same job in both versions.

The new event data uses 75:A3F8–A5F8 and 80 marks in 71:B18F–B1CF. The complete reader check finds all 1,278 Flax and assignment marks. The eight assignment comparisons and the ordinary visit cover 41,248 ticks and 16 translated panels. Run `python3 -B -m unittest tests.test_foxglove_orders`. To repeat from compatible images, use `tools.foxglove_orders_check` as `q` and call `q.u.paired(root, control, trial)`, `q.verify(root, control=control, image=trial)` and `q.gallery(root)`.

## Thomas and Fullbright

[The business proposal](../work/foxglove/firm/paired/index.html) · [Recorded counts](../work/foxglove/firm/paired/results.json)

This independent Flax study has digest `fbb4d1868a0c84735e826033d49332c7e33992b9ab1dd37568901d50a8a734a4`. It adds thirteen Steam records across four scripts. The power-on Flax return supplies the unmodified Old Town checkpoint at 169,770. Thomas was named Luna during creation. His relative in map 2E8 mentions another guest and sets F48D to 1. That places Fullbright in 2EE. The controller route talks to him at 174,816, accepts and speaks to him again. The alternate controller routes decline at either question, repeat the full visit more slowly and walk back into the hall after accepting. The replay resumes the successful controller walk from that checkpoint. It does not repeat the earlier battles on the new cartridge.

| Event | Steam | Script bytes, inclusive | Purpose |
| --- | --- | --- | --- |
| 542 | 65873, 65884, 65893, 65912, 65917, 65933, 65935 | 75:D4E8–D9D3 | Introductions, request and first choice |
| 543 | 65954, 66021, 66023, 66039 | 75:3080–3A06 | Proposal, second choice and instructions |
| 544 | 66077 | 75:D000–D04D | Asking again after accepting |
| 545 | 66083 | 75:D100–D127 | Refusal from either question |

The Japanese source matches after accounting for automatic line breaks, two menu separators and three pauses supplied by the original event flow. Steam’s text and punctuation remain intact, including three em dashes in the proposal. The wide windows use the game’s existing page reset. The English introduction adds two manual presses and the proposal adds five. The longer schedule separates the shared stops by 360 ticks. The regular one uses 240. Both schedules adjust the English confirmation on refusal by two ticks and the last advance before Fullbright’s final instruction by nine ticks to reproduce the original flag changes. These are test inputs. The game still waits for the player.

Native 4A 03 uses the actual name for the Thomas lead. Another protagonist with Thomas in the party hears “Thomas.” The English follows the same condition as the scene’s original positioning code. Four assisted visits check the stock name, I, eight W letters and Katarina leading with Thomas in the party. The first three change only the name. The last changes the lead, party and supporting flags. The invitation on that path follows the player’s position, 24 pixels farther left. Thomas remains the addressee.

All nine pairs preserve movement, control, coordinates, clock, RNG, the party and story flags over 52,960 ticks. The accept route returns control at 181,302, reaches 544 at 181,513 and returns control again at 181,672. Refusing leaves F48D clear and sets DC to F. Accepting leaves F48D set and sets DC to 1. The permitted trace differences are the stock name helper call and two earlier ticks of the refusal call. Four stationary closing pictures differ in 32 or 36 pixels in the fireplace flame. No pixels outside the 12 by 11 fire area differ. The walk out of the room ends on identical frames in the hall at 182,100.

The pixel checks cover 176 English panels and both selections in each menu. The selector and reader checks cover all 3,072 slots, 74,184 cursor probes, 718 newly reached marks and 1,916 total active marks in bank 75. Run `python3 -B -m unittest tests.test_foxglove_firm`. For a compatible pair and an empty directory, import `tools.foxglove_firm_check as q` and call `q.u.paired(root, control, trial)`, `q.verify(root, control=control, image=trial)` and `q.gallery(root)`.

## Four residents and a later sighting

[Central Pidona streets](../work/foxglove/streets/paired/index.html) · [Recorded counts](../work/foxglove/streets/paired/results.json)

The Alyssum trial is `d9c0ec282fd11da14892c633dfe7a4f0f8ad1d1a37e7a566a1165eeeaa0dd865`. Five new records occupy 75:E088–E296. Its 106 marks use 71:B921–B962. The full reader test covers 74,184 cursor probes, 2,582 active marks in bank 75 and all 3,072 selectors. The regular route starts with Katarina travelling by ferry from Myules. Three more controller visits resume the street checkpoint on the same cartridge. All four use ordinary movement and the real roaming residents.

| Script | Steam | Subject | Control returns |
| --- | --- | --- | ---: |
| 539 | 65756 | Recruiting for the Divine Order | 27,126 |
| 535 | 65722 | Town directions | 27,416 |
| 536 | 65731 | Ludwig | 27,292 |
| 537 | 65740 | The Archfiend Palace | 27,374 |
| 53F | 65822 | The Order went to the port | 27,296, 27,292 or 27,374 |

The three residents on map 000 all redirect to 53F if stage CE is 3. The three assisted replays set that nibble in F4D1 at tick 26,300. Their dialogues and return ticks are verified. The route that unlocks this story stage remains untested. The existing town flag condition is still the first instruction in each caller. The speakers keep their original window type, including the narrow shared reply from the resident who normally uses a wide window for Ludwig.

Steam provides a separate pause for directions and for the recruitment news. Each of those English replays adds one A press 150 ticks after starting the conversation. All seven final screenshots agree, and the comparisons cover 34,168 ticks and nine complete English panels. Run `python3 -B -m unittest tests.test_foxglove_streets`. The `tools.foxglove_streets_check` module exposes `verify()`, `probes()` and `gallery()`. Use `q.u.paired(root, control, trial)` and `q.verify(root, control=control, image=trial)` for a fresh compatible pair.

## The My Pidona and the Maximus lead

[Tavern and port comparison](../work/foxglove/pub/checked/index.html) · [Recorded counts](../work/foxglove/pub/checked/results.json)

The standalone Alyssum overlay is `ba24865f34204480eea90220e9bf3dd4516c3359b46aff014dc650ef8facd621`. Events 500 and 501 occupy 75:E2A0–E48F. Their 87 marks use 71:B964–B9A1. Six Steam records are covered.

- **501** uses Steam 63770, 63773, 63775, 63777 and 63788. Keep “Welcome to the My Pidona.” for now and revisit whether “My Pidona” is the intended pub name during editorial review. The three options and three Banter pages use the same first ready ticks as the original. B still takes Banter. Both attempts to leave with or without Souffle keep her in the party. The shared news reply 8B9 remains in Japanese on this standalone image.
- **500** uses Steam 63753. The clerk's destination is the constant place token 03. The compiler checks its Japanese slot and the corresponding Steam spelling Ryblov before rendering it. This removes a nested location lookup at ticks 25,290–25,294. Both recordings still set CE from 3 to 4 at 25,302 and return control at 25,466. Only this test adjusts a flag at the port checkpoint. Ordinary ferry service matches the control on every recorded field row.

The comparison covers seven paired Snes9x visits with 32,706 ticks and 13 complete English panels. Katarina walks to the pub from power-on. Other visits resume from her walk on the corresponding cartridge. All seven controls retain 2,100 aurums, the two party members and identical final screens. The reader test checks 3,072 selectors and 74,184 cursors with 2,563 active marks. Run `python3 -B -m unittest tests.test_foxglove_pub`. Use `tools.foxglove_pub_check` as `q` for `q.u.paired(root,control,trial)`, `q.verify(root,control=control,image=trial)` and `q.gallery(root)`.

## News from three taverns

[Five shared reports](../work/foxglove/rumor/final/index.html) · [Recorded counts](../work/foxglove/rumor/final/results.json)

The isolated image `d5cd38ea7904c37d5de55020a0fea26fece891233e3654f14daae2acc1834f0b` builds on the preceding Pidona tavern image. Events 8B8–8BC and their terminators occupy 75:E490–E72D. The 111 marks occupy 71:B9A2–B9F5. The native 8B7 dispatcher still selects the story response. The selector sweep covers all 3,072 events. The reader sweep tests 74,184 cursors including 2,674 active marks.

| Event | Steam | Report | Verification |
| --- | ---: | --- | --- |
| 8B8 | 70716 | Black Sparrow | Two pages from both What’s new? and Banter |
| 8B9 | 70727 | Ordinary news | Pidona and Myules, including the E and quiet fallbacks |
| 8BA | 70733 | Red coral | An extra four ticks of drawing and the same dismissal |
| 8BB | 70744 | Buné’s attack | Pidona and Yarmouth, same timing |
| 8BC | 70757 | Gwayne and the village | Three pages, both endings of the flag test, two visits to each |

The 12 Snes9x comparisons cover 49,184 ticks per image, 23 complete English panels and both characters. The first Pidona trip starts from power-on. It follows 501 → 502 → 8B7 → 8B9. At Yarmouth the ordinary Seahawk reply still uses the existing 62D translation of Steam 79100. Both visits use only the controller. The ten other comparisons seed selected story nibbles at saved checkpoints. The Myules test clears A7 to reach 4CE → 8B9. These checks exercise the original story tests without attempting to unlock each rumor in a full playthrough.

The Steam breaks require an additional A press for Black Sparrow and two for Gwayne. On the matched schedules the first common dismissal returns control at the original tick. The four-tick coral delay and a one-tick delay for the first page of the later 8BC branch affect first availability only. During the ordinary 8B9 reply, the original caller resumes at its end offset in the new script bank. Both tested callers return immediately at that offset. The proof covers the return to the field, not every possible interaction in unvisited pubs.

### Gwayne’s flags

The original tail writes 91 = F and branches on 96. Starting at 0 produces 1 and starting at A produces C. The two extra pages postpone each assignment by 367 ticks on this tape. The verifier compares every byte of F000–F4FF at every tick, including the exact write ticks. The only differing data in that region are these two nibbles while the dialogue is active. The first dismissal at 28,364 and the second at 29,366 agree. The second conversation starts with the new values and keeps them.

A scan of native scripts for the 33–36 flag instructions locates a 91 test in 6FA and 96 tests in 6E3, 6E4, 6E5, 6E7, 6EF, 6F1, 8B7, 8BC and B0D. Only 8BC runs during the differing frames. The test pins the scan and both observed continuations. It does not assert that this byte search discovers indirect flag reads in other code.

The flame animations can be at different points after the extra pages. The proof pins the coordinates and colors of all 21 changed lamp pixels after the Black Sparrow report and the 168 and 175 changed lamp and hearth pixels after successive Gwayne reports. All other exit captures match. The Myules and Pidona routes keep 2,100 aurums. The Yarmouth route keeps 1,800 after the ferry.

Run `python3 -B -m unittest tests.test_foxglove_rumor`. Use `tools.foxglove_rumor_check` as `q` to call `q.u.paired(root,control,image)`, `q.verify(root,control=control,image=image)` and `q.gallery(root)` on a compatible pair. `q.probes()` checks the standalone image.

## Muse in the dream world and at home

[Dream and invitation gallery](../work/foxglove/muse/final/index.html) · [Recorded counts](../work/foxglove/muse/final/results.json)

The standalone Delphinium trial is `4926f0f6b6a432e3743dd60cee7aff327680936b9eadf74a4c63f69ff0ba9ea3`. The compiler checks the Japanese dialogue, maps each role and speaker to the corresponding Steam record and preserves the common control bytes around both recruitment branches.

| Event | Steam | Script and terminator | Marker bytes |
| --- | --- | --- | --- |
| 569 | 67682, 67686, 67688, 67693, 67705, 67715, 67760 | 75:E7F8–ED52 | 71:BA0F–BABA |
| 573 | 68077, 68101, 68110, 68112 | 75:A600–A7C2 | 71:B1D0–B208 |

All 15 pairs start at Thomas’s recorded Nigella checkpoint at tick 139,572. These are assisted tests. They establish the original speakers, their rooms, player inputs and outcomes. They do not prove an uninterrupted walk through the Dream Eater quest.

**569.** The setup gives the game B5 = 1, B7 = 9 and 3F = F. It changes the local destination table pointer before the door’s existing `10 03` command to select the original entrance at F8:1412. The game loads map 008 and places Muse. The controller approaches her and starts the dialogue. The voice flag changes at 139,900 while Thomas remains on screen. Eight replays cover every answer in 67715. The compiler checks the original B76 pronouns and uses the matching full Steam answer for each protagonist. NPC slot 0F names Muse. The build checks the Japanese slot and its Steam spelling for “Lady Muse!”

The opening holds start at 140,003 and 140,139. The first manual pause starts at 140,277 and the shorter hold at 140,717. The original button break between “You’ve risked your lives...” and “For me?” stays in place. Steam 67760 says “It does my heart well not to be alone here anymore.” Keep this wording for editorial review. Drawing times inside subsequent waits vary by answer. The same taps work on both cartridges. The last movement completes at 143,135 with Muse in party slot two. The 512 × 224 dream effect repeats each horizontal dot. Pixel checks require both copies of every English dot, including “Charl...” as the message scrolls.

**573.** The ordinary house entrance on map 301 is selected by the controller after setting B5 = 1, B7 = E and 3F = 0. The invitation uses a live party-lead name and the Steam comma. A leading silent skip keeps the wide speech panel anchored to Muse. The menu still points at the visitor. The seven replays cover Luna, I, eight Ws, Thomas, Sarah, refusal and a full party. The full-party case closes after 68077 at 140,466 without a choice. “Never mind.” returns at 140,836. Acceptance returns at 140,887 and adds Muse. The six-member fixture retains its original members.

The field comparisons cover 40,686 ticks per cartridge, 129 complete English panels, identical party-state digests on every tick, 2,620 aurums and all 15 final screens. All 343 new marks are reached. The reader sweep checks 74,184 cursors, 3,858 active marks and 3,072 selectors. Run `python3 -B -m unittest tests.test_foxglove_muse`. For compatible pairs use `tools.foxglove_muse_check` as `q` for `q.u.paired(root,control,image)`, `q.verify(root,control=control,image=image)` and `q.gallery(root)`. The standalone reader sweep uses `q.probes()`.

## Muse’s locked door

[Comparison of eight voices](../work/foxglove/door/paired/index.html) · [Recorded counts](../work/foxglove/door/paired/results.json)

The independent Delphinium trial is `014307fffa8be9cd0ca3af9180c5c997091a000e5af80b3280f0b4435fbbcb31`. Script 54C occupies 75:A800–A8EA. Its 39 new marks occupy 71:B210–B22D. Tests verify no overlap with the 569 and 573 edits, including their marker bits. The question comes from Steam 66177. Both genders ask the same question. The call to the separate Steam phrase 36787 gives different answers for Julian, Thomas, Mikhail and Khalid and one shared answer for the four women. The compiler checks the original particle and reply helpers. It selects the English answers locally, leaving BB6 and B9B–B9D unmodified for other callers.

Thomas's original stage 4 checkpoint walk enters the house. That negative control matches every field row and every screenshot. The assisted cases change B7 to 0, 1, 2 or 3 before the walk enters the street on map 003, loading the door’s original obstacle. Separate speaker cases set A9 on that street. Thomas stays on screen. The party receives the question at tick 139,639, one or two ticks later than in Japanese. The same two button presses reach both pages and return control at tick 140,096.

The 12 pairs cover 19,616 ticks and 22 complete English panels. The bank sweep verifies 74,184 cursors, 3,554 marks and 3,072 selectors. Run `python3 -B -m unittest tests.test_foxglove_door`. Use `tools.foxglove_door_check` as `q` for `q.u.paired(root,control,trial)`, `q.verify(root,control=control,image=trial)` and `q.gallery(root)`.

## Dream inventory timing study

[Play the three captures at normal speed](../work/foxglove/items/checked/index.html) · [Recorded counts](../work/foxglove/items/checked/results.json)

Both 572 variants remain separate for timing review. The player sees a 64-character Steam message, 68005, and then the names of the dream items in the bag. The three conditional records 68014, 68023 and 68032 select Dream Gem, Tapir’s Teardrop and Silver Glove respectively. Each item operand is constant. The builder checks the corresponding slot bytes and Steam names and keeps the original inventory tests. Steam 68036 says that the Silver Glove does not fade away.

| Variant | First hold | SHA-256 |
| --- | ---: | --- |
| A · original timer | 66 ticks | `502b8c95e6a353af27d523970cdcb5e06d9dfc653683f6c8625e631b6d1815cb` |
| B · longer timer | 162 ticks | `5739c4b3cbebe781c7c9758bd9537b3b16ef304a22a6886c99227eccda9a87db` |

The script and terminator occupy 75:EF58–F128 and use 62 marks in 71:BAFB–BB35. A and B differ in one script operand at 75:EFDC. Both begin the first hold at 148,346, six ticks after Japanese because of the extra lettering. B gives 1.6 seconds more reading time. With all three items the final manual pause starts at 148,959 in B. The original A press at 149,000 still works. The later item timers, first cleanup instruction, inventory updates and return to 56A at 149,058 preserve their original behavior. The party regains control at 149,059.

These are assisted comparisons. They use the [earlier 56A fixture](pidona-watch.md) and Thomas’s saved checkpoint. Seven continuations resume just before the 572 call on each image. Together they test all eight subsets by placing single copies in empty bag slots. Each timing trial compares 21,844 ticks and 24 panels. The game removes the Dream Gem and Tapir’s Teardrop and retains the Silver Glove. The same checks cover the empty bag. Each side retains 2,620 aurums and the change to B7 = E. The movie uses all 801 successive video callbacks per image including repeated frames. The original screenshot tests separately verify the keyframes in this playback.

Run `python3 -B -m unittest tests.test_foxglove_items`. For `tools.foxglove_items_check` as `q`, call `q.verify(hold=32)` or `q.verify(hold=80)`. Reader sweeps for each image cover 74,184 probes, 3,577 active marks and 3,072 selectors.

### Dream chests on map 00D

[Compare the chest messages and their outcomes](../work/foxglove/chest/paired/index.html). This independent 56C trial on Delphinium has SHA-256 `066be4e937459ad946818bddea29cde552ada23ba64cd452ec0734209d9c136b`. It leaves both 572 timing options separate. The 572 comparison above now includes the three affected bag slots for every subset at tick 149060, after the same A press at 149000.

The chest starts 56B. At stage 8E = 0 it assigns item EF (Tapir’s Teardrop) and calls 56C. At 8E = 1 it assigns DF (Dream Gem) and calls the same event. The third reward BF (Silver Glove) uses 801. We keep the original award command, rejection branches, increment and window anchor. English 56C chooses the name using the incremented stage, with both fixed item IDs and their Steam slot names checked against the original callers. Steam 67844 uses an article token, which resolves here to “a” after “It's” or “A” at a sentence start. A9 = 6 selects Katarina and 7 selects Monika, despite the reverse order in Steam. Longer lines wrap between sentences. The shared rejection notices and the 801 receipt remain Japanese.

The comparison starts from Thomas’s recorded entrance checkpoint at 139572. It sets the dream flags and redirects the doorway to the original dream room. Controller inputs walk to the chest. At 140150 the fixture sets stage, voice and bag conditions. The 24 assisted pairs cover all eight voices for each translated item, the Silver Glove, three full bags, two existing stacks and two stacks at 99. The five rejected rewards leave the item counts and progression unchanged. Successful awards add exactly one item. The third award sets the original treasure bit. These checks exercise the actual room, event and bag code without proving a complete journey to the dream.

All 24,672 paired ticks agree on position, control, RNG, clock, party and 2,620 aurums. The final text cursor appears 8–15 ticks later in English. Each translation is visible by 140212. The A press at 140410 returns control at 140416 and the walk right ends at (160,160). Both the early and late captures of each translated message match the Bold font exactly at 512 × 224. After the Thomas and Mikhail Teardrop receipts and the extra Thomas stack case, the last picture has 30 different pixels in the fireplace. The verifier pins both animation crops and rejects differences outside that 12 × 7 area.

The script spans 75:AA00–AC88. Its 107 markers use 71:B250–B2A1, and its selector starts at file offset 411B1C. Mesen checked 74,184 offsets, 3,622 active hits and all 3,072 selectors. Run `python3 -B -m unittest tests.test_foxglove_chest`. With `tools.foxglove_chest_check` imported as `q`, use `q.u.paired(root, control, image)` in a fresh directory, then `q.verify(root, control=control, image=image)` and `q.gallery(root)`.

### Dream chest inventory refusals

[All chest outcomes](../work/foxglove/bag/rewards/index.html) · [First two items only](../work/foxglove/bag/corrected/index.html)

These experiments use Geranium `c95ce86d` as the control. The 56C study `03b5864d` handles the original full-bag message for the first two items. The separate 56B study `87d2587f` handles the Silver Glove. Together they produce `715042e901413450ca3e9088792e04eafe24c053021a9f0fb52846f6f3604814`.

| Route | Source | Outcome |
| --- | --- | --- |
| EF or DF, success | 67844 | Existing Teardrop or Gem receipt, all eight voices |
| EF or DF, full or 99 copies | 16739 | The original 56C sends both failures to B55 |
| BF, full bag | 16739 | The 801 helper also sends this case to B55 |
| BF, 99 copies | 15550 | The 801 helper has a distinct capped-stack reply |
| BF, success | 16811 and 16854 | B56 receipt and treasure flag. Steam continues Katarina’s reply in the next record |

The four additional Steam records are limited to this particular chest. The other callers of B55 include 0F8, which assigns 5E, and 801, which can consume an item supplied from outside that event. The native command `3A 01` reads the item from 7E:EF01 and displays the Japanese item name. Workshop command `45` at C0:2F22 instead reads a word as an address and tests the byte stored there. Using `45 01` directly would interpret the item ID and the byte after it as a pointer. The two local scripts therefore use the existing assignment and award logic plus the three verified fixed item names. Shared 801, B55, B56 and their other callers retain their original routines. Inventory refusals elsewhere can still be Japanese.

The first two awards use the new 56C at 75:4B50–502C, including its separator. Its 218 marks use 74:B5BA–B655. The earlier 107 marks still belong to the inactive Geranium copy. Both failure destinations lead to the translated refusal. Three forward jumps sit between existing conditional branches and the letter blocks. A diagnostic initially modified the opcode instead of the offset before three of the stage checks. Three success variants then read refusal data. The final tests require the correct five-byte conditional prefixes, every success path’s exact ink and the original return tick. No diagnostic image is part of the combined result.

The third award uses 56B at 75:C970–CFA9 and 286 marks at 71:B63E–B705. Only its fixed BF tail replaces the transfer to 801. The item assignment, three-way award test and treasure write remain in the original engine. The first attempt wrote the treasure flag after the new receipt, which changed saved state for several ticks. The final script checks A9 and uses harmless command 46 to keep the write at the original tick, 140184–140187 according to voice. Both sides have the original item and flag values when they leave the room’s message. The ending rightward walk is identical.

All 60 pairs use the same assisted setup as the earlier chest recording. They cover 24 full bags, ten capped stacks and 26 accepted rewards including two second copies. All 61,680 paired ticks agree on movement, control, party, RNG, funds and saved-state trace. A button press at 140410 returns control at 140416. The first two receipts reach their end cursors on the original tick. The other messages use extra drawing time before the wait, up to 34 ticks for Monika’s Silver Glove receipt. No additional page is required. All 120 message captures match the complete expected Bold ink. The room and handoff pictures compare exactly.

For polish, Steam 16739 uses “over encumbered” and 15550 has several comma joins after the item, including “Silver Glove, I already have enough.” Both remain as written. The extra space at the end of Khalid’s item token in 15550 is treated as token padding, keeping the exclamation mark against the item. The 132-pixel middle row of Mikhail’s full-bag response uses native automatic wrapping. Its final 126-pixel row preserves the top line.

Run `python3 -B -m unittest tests.test_foxglove_rewards`. The Mesen sweep checks 3,072 selectors and 74,184 reader positions with 5,593 active marks. Import `tools.foxglove_rewards_check` as `q`. Use `q.t.paired(root, control, image)`, `q.verify(root, control=control, image=image)` and `q.gallery(root)` for a fresh combined comparison. The isolated 56C evidence uses `q.verify(q.u.ROOT, joined=False)`.

### Ryblov from the Pidona ferry

[Port, street and two tavern floors](../work/foxglove/ryblov/second/index.html). The Violet control `f6df97cf` and isolated `92f44dfd87381a7217a0e45f60662c3b0de51674ccdc66ee50679a0bf6a11d2b` both start from power-on. Katarina reaches Pidona via Myules and selects the ticket to Ryblov. The port, four moving pedestrians, pub attendant, patron at the bar and four upstairs diners all use controller input. The 30,488-tick walk is identical on every trace column. New checkpoints from each walk support 13 controller continuations. An additional assisted check sets D9’s 02 bit before the merchant conversation and stops at the company prompt.

| Scripts | Steam records | Check |
| --- | --- | --- |
| 701, 702, 706, 707 | 46629, 46640, 46687, 46694 | Street gossip, the traders and the search for Tatyana |
| 6FB, 6FC | 46529, 46532, 46534, 46536, 46553 | Greeting, all three selections, the B shortcut and the runaway daughter |
| 6FF | 46597 | A patron talks about the tower |
| 700, 703, 704, 705 | 46611, 46651, 46658, 46676 | Route to the tower, treasure, Naj’s history and the Child of Destiny |

The source check compares every Steam English page and the Japanese wording. It disregards source line breaks and recognizes the katakana and hiragana variants of “へ” in 700. At 702 the SFC uses a long vowel mark where Steam uses “一” and lacks a period at the next line break. The Rzhyev family spelling, em dash, “Whadda Ryblov” greeting and “What's the low down?” all follow the supplied English. In 707 a 139-pixel final line automatically scrolled away the first line in the small window. Using the game’s wide panel preserves the full speech in three lines and one press.

A single skipped cell keeps the 700 map flag at 30972, including the verified change at 7E:F476 from 00 to 08. The greeting wraps after “Welcome to” to keep menu input available at 30176. Choosing B still selects the banter response. The original 703 trade gate leads to ACF and AE2 under the assisted flag. Its company menu remains Japanese. Steam has one extra manual pause in each of 6FC, 703, 704 and 705. Those four comparisons add an A tap while the original box waits. All 15 pairs agree on movement, control, clock, funds, party and quest flags across 40,161 paired ticks. The four extra taps advance the fireplace or candle animation differently at the end. The checks pin the differing images and pixel counts. All remaining return pictures match.

The three occupied spans are 75:0D60–10AF, 75:B358–B766 and 75:D128–D26D. The 447 marks use 74:ADFC–AE65, 71:B37B–B3FC and 71:B735–B75D. The Mesen sweep verifies 5,890 active marks in 74,184 probes and all 3,072 selectors. The gallery checks 21 panels against the Bold glyphs, including three different tones of red for the selected response. Run `python3 -B -m unittest tests.test_foxglove_ryblov`. Import `tools.foxglove_ryblov_check` as `q`. For a fresh pair use `q.u.paired(root, control, image)` then `q.verify(root, control=control, image=image)` and `q.gallery(root)`.

### Ryblov’s Rzhyev household

[Entrance, family conversations and handoff](../work/foxglove/family/paired/index.html) · [Comparison counts](../work/foxglove/family/paired/results.json)

The isolated overlay on Lily `989e78ef` has SHA-256 `07525bb2d587d0ac1b8b42174f70224d518af7ed044121dd1e3c0474c07c2643`. Four speakers have four Steam records. Each map entry points to a native event consisting entirely of speech. The Japanese comparison ignores line breaks and accounts for one missing full stop in Alexei’s SFC text between です and すえ娘. English retains Steam’s names, words, punctuation and two pauses.

| Event | Steam | Speaker | Native wait | English waits | Control returns |
| --- | --- | --- | --- | --- | --- |
| 709 | 46724 | Alexei | 30028 | 30029 | 30220 |
| 70A | 46731 | Nikolai | 30753 | 30748 | 30941 |
| 70B | 46740 | Vera | 30805 | 30811 | 30993 |
| 70C | 46749 | Boris | 30605 | 30584, 30819, 31032 | 31222 |

Katarina reaches the house via the Pidona ferry. The two 30,720-frame power-on traces match throughout. Each run saves its own three controller checkpoints in the entrance hall and upstairs. No flags, positions or party members are injected. Each of the four visits is a separate continuation. Boris’s Japanese speech waits until the same final A press as his three English pages. The English tape also taps A at 30780 and 30998 to advance the first two pages. Each English panel matches the Bold glyphs exactly, including Vera’s fourth line.

All 33,436 paired ticks agree on map, position, control, clock, funds, party and story state. After Boris’s speech the final pictures differ in 16 background pixels in the upper-right corner, across x250–255 and y20–30. The test pins both hashes and the difference bounds. The character states and the other three handoff frames match.

The scripts and separators occupy 75:63C0–656C and 75:6D00–6E88. Their 171 marks use 74:B8C8–B8FD and 74:B9F0–BA21. Mesen checks 74,184 reader positions with 6,620 active hits, plus all 3,072 selectors. Run `python3 -B -m unittest tests.test_foxglove_family`. Import `tools.foxglove_family_check` as `q`. For a fresh paired recording use `q.u.paired(root, control, image)`, `q.verify(root, control=control, image=image)` and `q.gallery(root)`.

### Faros and the war with Stanley

[Street, house, pub and outcome comparisons](../work/foxglove/faros/timed/index.html) · [Counts](../work/foxglove/faros/timed/results.json). The isolated candidate `6f3e155af30ac267d12a9ef08d7786c5bc520c765d8670a076b196da052b6f26` uses Acacia `b1499166` as the control.

| Scripts | Steam records | Coverage |
| --- | --- | --- |
| 711, 712 | 63110, 63113, 63115, 63117, 63125, 63136 | Fiery Faros, three choices, B shortcut, pub banter, news and an assisted company diversion |
| 715–719 | 63190, 63203, 63216, 63229, 63243 | Five residents on the street |
| 71A, 721 | 63250, 63399 | Stanley map discovery and a reply in another house |
| 71B, 71C | 63261, 63271 | The same two postwar answers for the four gated residents and the recruiter |

Each side follows the Pidona ferry from power-on to Faros. The 28,775-frame cold recordings match on all trace columns. Eleven controller branches start from each side’s own checkpoint at 28,740. The counter’s first draft opened the menu two ticks early. Two skips after the greeting restore the original menu wait at 30,690. The second choice reaches 713 and B30, followed by B2D and B2E. The comparison stops at the member prompt. B takes the same banter response as the third choice. The upstairs 71A assignment sets 7E:F471 from 10 to 30, and both scripts reach the end at 30,803. The 721 encounter follows the original 720 test without changing the alternative visitor speech.

Eleven additional pairs use assistance. One sets the business flag D9 to 2 at arrival. The original branch reaches AD0 and AE2, ending at the unchanged company prompt. Ten pairs set DF to 1 or 2 and walk to each of five speakers. Those probes confirm the original war guards, speeches and handoffs. They do not simulate a campaign. The mercenary offer in 71D remains untouched.

The 23 pairs agree across 65,537 ticks on map, coordinates, control availability, clock, wallet, party and story state. All 41 translated panels match the expected Bold pixels, including three selection colors. English keeps Steam’s two additional pauses in 718 and one additional pause in each of 711 banter, 717, 719 and 71B. The final input and return frame stay aligned. Three pictures after dismissal vary by 14 or 58 animation pixels. The B shortcut also changes one pose byte at 7E:D9B8. The checks pin these image hashes, bounds and counts, compare the actor bytes and reject changes on other returns.

The scripts and separators use 75:8B10–8C99, 75:A8F0–AB95 and 75:D9D8–DC15. Their 325 marks occupy 71:AE72–AEA3, 71:B22E–B282 and 71:B84B–B892. Mesen checked all 3,072 selectors and 74,184 reader probes with 7,069 active hits. Run `python3 -B -m unittest tests.test_foxglove_faros`. Import `tools.foxglove_faros_check` as `q`. In a fresh folder call `q.u.paired(root, control, image)`, `q.verify(root, control=control, image=image)` and `q.gallery(root)`.

### The road to Stanley

[Faros to Stanley](../work/foxglove/stanley/timed/index.html) · [Counts](../work/foxglove/stanley/timed/results.json). Purslane `e87d14f2` supplies the original 71A route. The isolated Stanley overlay has SHA-256 `64b0a1b471a24e3c54168409898e65270e2dff35bb2c13420373d172618b61f5`.

| Scripts | Steam | Route |
| --- | --- | --- |
| 024, 025, 026, 027 | 73040, 73051, 73064, 73075 | Street opinions on the war |
| 028, 029 | 73084, 73097 | A worried brother and a neighbor |
| 02A, 02B | 73106, 73116 | Reports of the Temple Ruins and hideout |
| 02C, 02D | 73130, 73137 | The five speakers after either war result |
| 037, 038 | 73446, 73449, 73451, 73453, 73462, 73472 | The Stanley Ovation, all choices and the B shortcut |

Katarina’s power-on controller route talks to the sister in Faros, leaves town, selects Stanley on the world map, and enters a house there. Both 36,386-tick traces agree. Four street opinions, two family house visits and four pub paths branch from those recordings. The member branch reaches the original 039 and stops at B2E. All selections become available at the native tick 35,054. English preserves Steam’s dialect, including “we’d’ve”, as well as the supplied “benefitting”.

The 14 other comparisons have explicit assistance. Ten set DF to 1 or 2 before approaching one of four pedestrians or the recruiter. The same flags produce opposite reports to Faros. One sets D9 to enter the business branch at AD1. One clears the Faros bit before 028 restores it. Two set 95 to 8 or D to test both additional replies. The original 02F recruitment offer remains Japanese. These tests cover the conversations and assignments without completing the war.

The first English draft marked the ruins one tick late and the hideout six ticks early. The final version issues the original 028 command ahead of the third line, the 02A command before the last glyph block and the 02B command after six skipped blocks. The Faros, ruins and hideout discoveries change 7E:F471 at ticks 36,764, 36,743 and 36,764 respectively. The same control, funds, party, quest and position traces hold for all 66,097 paired ticks. Sixteen Steam records produce 27 checked panels. The sole extra manual pause in 029 leaves 14 different fireplace pixels after closing. All actor states and remaining return pictures match.

The two spans including separators are 73:A210–A701 and 73:AC88–ADC2. Their 306 active marks occupy 72:CF12–CFB0 and 72:D061–D088. Mesen checks 147,912 probes and all 3,072 selectors. The cumulative marker counts are 1,110 in 73 and 7,069 in 75. Run `python3 -B -m unittest tests.test_foxglove_stanley`. With `tools.foxglove_stanley_check` as `q`, call `q.u.paired(root, control, image)`, `q.verify(root, control=control, image=image)` and `q.gallery(root)`.

## Four more Pidona workshop recruits on Tamarind

[Controller and recruitment comparisons](../work/foxglove/smiths/first/index.html) · [Check totals](../work/foxglove/smiths/first/results.json). The isolated overlay on Tamarind `64b0a1b4` has SHA-256 `3624e0d5605aa45803205ea99d2200ddf3e7e81fe0537859eb6346b9726cf947`.

| Town | Event | Steam records | Snes9x talk frame | Storage including separator |
| --- | --- | --- | ---: | --- |
| Stanley | 02E | 73142, 73157, 73232 | 35,814 | 73:B248–B404 |
| Ryblov | 710 | 46903, 46918, 47006 | 30,166 | 73:B9C8–BBD5 |
| Faros | 723 | 63480, 63495, 63570 | 30,769 | 73:B480–B70C |
| Wilmington | 730 | 78797, 78812, 78900 | 30,623 | 73:BFC0–C220 |

Each Japanese script matches the Pidona recruit in 521 except for the original recruitment flag F3, F5, F4 or F6. The 12 Steam records retain each local account and acceptance. Each of the four middle records contains the same eight appeals to return. Steam’s two acknowledgement pages at 73232 and 47006 are reflowed over the original three manual stops. Wilmington needs two additional taps at the original speaker swaps because the windows overlap near the counter. The first shorter diagnostic tape still has the A71 menu opening at its last frame. The paired proof includes both original taps and continues to A73. The other three locations keep the appeal visible while the worker replies.

Katarina reaches each smith from power-on using controller input. These four visits establish the first two pages and the early exit at C0 equal to zero. Another 32 visits restore those checkpoints, enable recruitment at 7E:F4CA and exercise A9 at 7E:F4BE for all eight voices. They establish the alternate dialogue and game outcomes with assisted quest progress. They do not play through unlocking the workshop. The original A71 choice and A73 response allocate the recruit to weapons. The flags, event activity, player coordinates, maps, game clock, funds, party and quest state match on every one of the 192,540 paired frames. The 264 panel comparisons include exact Bold ink checks on the 200 translated stops and matching original assignment screens. The game save after Stanley is the same 8,192 bytes on both ROMs, with SHA-256 `7b8952b01b65c2ae69a4bc400c3e0d2f8889118231dfdef5155fd92259c3e937`. A fresh Snes9x process reloads the workshop, 1,800 aurums, the assignment flag and recruitment progress 22.

The stock low-pair instruction `07 6E` calls the eight-voice routine at 73:C268–C75B once per acceptance. This fifth selector adds no message count. Entry 76E was empty, and checks find no direct references in native or expanded event data and no matching actor pair in the scanned 38:0000–E0FF range. An earlier candidate 731 failed the actor-byte guard. The test covers the known direct references. Computed references outside the recorded paths remain an audit limitation. For a one-town fallback, `t.build(base, inline=0x2e)` embeds the responses directly with every other selector preserved. This option has a checked image and layout only.

The interpreter reaches nested depth one, saves the caller and limit at 7E:D51D and returns at the original pause. The displayed script ID remains the last helper until the transfer, just as it does after the original Japanese subroutines. Eight emulator state restores during the appeal agree across 11,494 additional frames and every subsequent picture. Mesen checks 3,072 selectors and 147,912 CPU routes. The 688 new marks bring bank 73 to 1,798, with the same 7,069 in bank 75. Wilmington crosses the bitmap split at 73:C000.

Run `python3 -B -m unittest tests.test_foxglove_smiths`. The following regenerates all isolated evidence in a fresh private directory.

```python
from tools import foxglove_smiths_check as q, foxglove_smiths_save as s
t, u = q.t, q.u
root = t.ROOT / "fresh"
base = t.parent.read()
trial = t.build(base)
u.paired(root, base, trial)
q.verify(root, control=base, image=trial)
q.probes(root, record=True)
s.record(root, base, False)
s.record(root, trial, True)
s.verify(root)
(root / "index.html").write_text(q.gallery(root))
```

## Wilmington on Gentian

[Wilmington residents and Fullbright](../work/foxglove/wilmington/aligned/index.html) · [Counts](../work/foxglove/wilmington/aligned/results.json). Independent candidate `2524185283e537491cce2e47da7c3b1cdef6db9d08a28770c709177558ca999e` uses Gentian `d654ff7d`.

| Scripts | Steam records | Coverage |
| --- | --- | --- |
| 72C–72F | 78763, 78772, 78779, 78786 | Four town and inn residents, including the trade agent |
| 725 | 78567, 78578, 78590, 78592, 78605, 78630, 78632, 78640 | Greeting, choices, Abyss League proposal, accept or decline |
| 726 | 78653 | Fullbright declines when the party count reaches six |
| 727 | 78661, 78705, 78707, 78715 | Dophore Group proposal and both answers |
| 728 | 78718 | The shorter menu without “Talk shop.” |

The power-on controller tape follows Katarina’s ferry through town. It provides the four approaches and a control at the locked office door, where B4E still calls BB4 in Japanese. Fullbright’s visits use assisted business flags at frame 32,204 before entering the building. The full-party branch sets the count to six only. The ordinary recruit branch adds member 17 and increases the party count from two to three. Separate checks exercise the B button, both contracts, each refusal and the shorter menu from three different gates. The alternate trade agent path sets D9 before 72F, follows ACD into AE2 and stops at its untranslated high-resolution company prompt.

Steam 78763, 78605 and 78661 each have one more manual pause than the Japanese event. The extra press falls within the same reading interval. Steam 78567 uses fixed place 18, verified in both languages as Wilmington. The original reads this constant through 7E:D56D–D574 at ticks 32,999–33,006. English draws its literal name in Bold. The 384-pixel refusal in 726 lost its first row in the smaller box. Its local 4F1D now gives it the wide box, with all three rows verified. Five skipped dispatches after 78640 restore DC to D at the native tick 34,554. Both acceptances still use unmodified 729 and 72A. Recruitment still uses 72B. The matched routes agree in activity, events, funds, party, flags, location, clock, RNG and final pictures across 58,218 frames per image.

The four intervals including NULs are 73:CC48–CEF6, 73:D360–D77D, 73:D9B0–DE00 and 73:DF68–DFF8. The 587 new marks bring the bank to 2,582 with bank 75 still at 7,069. All 147,912 CPU probes and 3,072 selectors passed. Recheck with `python3 -B -m unittest tests.test_foxglove_wilmington`. With `tools.foxglove_wilmington_check` as `q`, use `q.u.paired(root, control, image)`, `q.verify(root, control=control, image=image)`, `q.gallery(root)` and `q.probes(root, record=True)` for fresh isolated evidence.

## Vanguard from Cassava

[Open the before-and-after gallery](../work/foxglove/vanguard/options/index.html). The standalone build
on Cassava `c5e6b041` is `509e70fe6aaacab0b8d07f719f0cf612fb7d1525f650f0804b9727650f7ee811`.
It adds 18 Steam records in 15 scripts using 393 Bold block starts. The compiler checks each Japanese
span against the local Steam cells and keeps every English word and punctuation mark. It guards the
actor IDs, native source bytes, free mirrors and existing selectors before assigning bank 73.

| Script | Steam records | Coverage |
| --- | --- | --- |
| 5EC, 5ED, 617 | 77346, 77364/67/69/71, 78503 | Two patrons, bartender greeting and all three choices |
| 603–605 | 78225/32/39 | Murder reports through four residents and the bartender |
| 606, 608–60C | 78246/63/71/81/92, 78303 | Couple, mayor, ocean, Mahzoz, legends and Mount Louv |
| 60D–60F | 78312/21/37 | Moving Vanguard, disbelief and at-sea refusal |

The paired walk follows Katarina from power-on to Pidona and the ferry. Both arrive at the
Vanguard harbor at 27,780, exit the warehouse at 28,680 and reach the square at 28,989.
Each cartridge restores its own checkpoint. All eight ordinary conversations, the four bar
commands and the regular ferry use controller input. Twelve additional pairs set one documented
WRAM byte at a checkpoint. These use the murder reports (97=2), the alternate moving map
(97=A), the three alternate ferry states (9A=1/2/3), trading and the dolphin branch. They prove
the responses independently of the preceding quests. The shop, party and dolphin attempts stop
at their original handoffs. All remain in the same gameplay state on both images.

The ocean, legends and at-sea reports each add a manual stop. The 222-frame reading schedule
holds the corresponding Japanese page to the same final dismissal. Mahzoz and Mount Louv
keep the native discovery command on ticks 29,165 and 29,726 respectively with four and one
skip commands. The alternate murder routes leave both map markers unchanged. The early
private option trial joined two pub lines. The retained build encodes each choice break and
checks the entire selected and unselected raster. B on this menu follows the original banter path.

All 26 pairs agree for 59,681 sampled frames on actor, map, position, active state, stack depth,
timer, RNG, funds and the full F000–F4FF digest. The verifier checks the 29 English panels
and return pixels. The Mesen probes covered 3,072 selectors and 147,912 reader calls, retaining
all 7,069 prior bank 75 markers and reaching 3,174 in bank 73. The cases in 610–612 are
bypass checks here. Only 610 previously had English.

```python
from tools import foxglove_vanguard_check as q
before = q.t.parent.read()
after = q.t.build(before)
root = q.t.ROOT / 'fresh'
q.u.paired(root, before, after)
q.verify(root)
q.probes(root, record=True)
(root / 'index.html').write_text(q.gallery(root))
```

Run `python3 -B -m unittest tests.test_foxglove_vanguard` to recheck the retained evidence.

## Vanguard’s alternate ferry menus

[The two boarding prompts and their destinations](../work/foxglove/launch/paired/index.html)
use six more Steam rows, 78390/94/96 and 78410/15/19. The standalone build adds
611 and 612 to the preceding Vanguard trial in 73:E4F0–E59A, with 24 markers.
Its SHA-256 is `d868c8664d8157fb5c871074db97262790365cef3988bbdbe80f95a8b08d271f`.
Both native pauses and both ways of declining use their original timing. As with the other
ports, the fixed destination uses the English name from the verified location slot.
The six dispatches through the Japanese spelling of World’s End at 28,297–28,302
are the only depth differences. Arrival, active state, funds, party and RNG agree throughout.

The 11 paired replays cover 46,642 samples and 27 English ink checks. The power-on trip and
regular ferry require no assists. The alternate states set 9A and, for some 612 branches, 89
or BB at the dock. 611 reaches the world map and responds to directional input. 612 can
land at 166 or take the small boat on 167 back to the dock. The proof ends at those screens.
The Mesen sweep checks 147,912 samples and all 3,072 selectors.

```python
from tools import foxglove_launch_check as q
before = q.t.parent()
after = q.t.build(before)
root = q.t.ROOT / 'fresh'
q.u.paired(root, before, after)
q.verify(root)
q.probes(root, record=True)
(root / 'index.html').write_text(q.gallery(root))
```

Run `python3 -B -m unittest tests.test_foxglove_launch` to recheck the retained evidence.
