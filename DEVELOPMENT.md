# Romancing SaGa 3 translation development

## 2026-12-27 — Phase 7A.2 Japanese resource search

[Report](work/phase7a2/index.html) · [Method and follow-up](docs/phase7a2.md) · [Tests](work/phase7a2/tests.log). The owner approved this additional search after 7A. Keep Blackberry unchanged. The diagnostic branch is for disposable captures only. Watch the FE:FA00 rank tiles in later tournament rounds and FD:0140 formation records with smaller parties. Retain the prior editorial queue and playtest plan. A separate matching disassembly is under discussion.

## 2026-12-27 — Phase 7A automated audit

[Scope and reproduction](docs/phase7a.md) · [Private report](work/phase7a/index.html) · [36 tests](work/phase7a/tests.log). The owner approved 7A after discussion and plans a personal playthrough later. The existing Blackberry ROM and patch are unchanged. Preserve Steam text, logging even small corrections for review. The automated pass produced 126 partial matches and eight controls-only records for scene review. No new player-facing defect was confirmed. The old menu checker now recognizes the map repair. The cabin attribution for 48473 is corrected in the comparison. Leave subsequent stages for separate agreement. Earlier stops below are historical.

## 2026-12-27 — Blackberry released · Phase 6 discussion

[Release](docs/blackberry.md) · [21 pairs](work/blackberry/index.html) · [22 release tests](work/blackberry/release-tests.log) · [9 dashboard tests](work/blackberry/dashboard-tests.log). The owner approved both the unchanged random draw logic and the 2.7-second message. The release is identical to the checked decd9d7f candidate. The 4b33e268 IPS reproduces it from unheadered Japanese v1.1. Use tools.story_images.BLACKBERRY.read() for the verified parent. Preserve Damson and earlier pairs.

Phase 5 added 1,567 distinct records in 654 additional scripts, reaching 3,022 and 1,220. The counters stopped at 68,390,418 tokens and 184,735 seconds before approval. The Phase 5 interval used 5,475,234 goal tokens over 9h 00m 51s active, or 286 records per million and 174 per active hour. The 9h 36m 15s between IPS files includes the wait for approval. The report now accounts for the three dormant nearby matches and retains the earlier breakdown.

Stop here for Phase 6. The 93% planning estimate credits the completed inventories plus existing tests. No Phase 7 testing or editing is authorized. Agree on the scope with the owner first.

## 2026-12-27 — Blackberry combined trial

Follow-up · [21 passing tests](work/blackberry/range-tests.log). All 543 original glyphs in the ten credited events that retain their native entry points lie within 15 replaced regions. A simulated one-character gap fails the new check. Rebuilding left the trial and IPS hashes unchanged. The candidate ledger has 3,022 entries in 1,220 scripts. The nearby scan returns only 50543 and 50562 in 48E and 50588 in 48F, all beyond the documented return. No additional playable insertion was identified. Both release decisions remain outstanding.

[21 pairs](work/blackberry/index.html) · [Inventory and open decisions](docs/blackberry.md) · [Measurements](work/blackberry/verified.json) · [20 tests](work/blackberry/tests.log). One agent. At review 68,369,315 goal tokens and 184,516 seconds. No release. Damson is still the verified parent. Blackberry decd9d7f combines Loquat with hold 80 and Bilberry. Its in-memory IPS is 4b33e268. The earlier trial control files are reused. The original menu and random destinations, 64 quest scripts, speaker redirects, eight dream settings, six draws, prize sequence and four diagnostic combinations pass. The 7818 byte match is the place name inside 82439. Count the 16 entries once after publication.

Await the two owner decisions on the Zweig draw and Muse timing. If both recommendations are accepted, reuse tools.blackberry.changes, SHA and review with checkpoint.publish on the same Damson parent. Update story_images, project_progress, the dashboard and release links at staging. Recheck the final Phase 5 inventory and stop for the Phase 6 discussion. A different timer or tournament implementation needs new captures for the changed digest. Keep the existing trials and Damson evidence. No hardware or Phase 7 work yet.

## 2026-12-27 — Workflow comparison and Damson follow-up

[Progress and scope](work/damson-scope/index.html) · [15 tests](work/damson-scope/tests.log) · [Event list](work/damson-scope/results.json). At the request the goal counters read 68,202,714 tokens and 183,612 seconds. The post-pivot average was 592,841 tokens per active hour. Counting the 40m 20s since Damson, Phase 5 averaged 175 distinct accepted Steam entries per elapsed hour and 293 per million goal tokens. The earlier Jonquil sample averaged 94 entries per elapsed hour. No equivalent token start is recorded for Jonquil. The fixed snapshot uses Toronto time.

On Damson, field_speakers.coverage compared the six 4F 5C speaker scripts to the original compilers and checked subsequent jumps. Mesen selected 312 of 334 candidates, exactly matching the expected addresses. The remaining three credited native events delegate to 972 and 977. The two ordinary selected events without markers are 902 (BC5 and BC6 supply replies) and 930 (the thirteen award callers already supply the wording). The four prologue cards have a separate renderer. Compare all 64 script bodies again at the combined checkpoint. Retain the cached full and speaker samples separately. Run python3 -B -m unittest tests.test_field_speakers tests.test_loquat tests.test_sloe tests.test_bilberry.

Only Katarina's historical opening sample entered BE0. The earlier branch tests cover the other applicable roles too. The opening counts concern historical event IDs and first English passages. Full playthroughs remain deferred. No new release or Steam credit. The Loquat decisions remain open.

## 2026-12-27 — Bilberry, field choices and the original diagnostic menu

[Source reconciliation](docs/bilberry.md) · [Six pairs](work/bilberry/index.html) · [12 tests](work/bilberry/tests.log). The report passed all 29 local link checks. One agent. At review 68,175,205 goal tokens. No new Steam credit. Keep Damson staged until the next combined checkpoint.

Found the BFB diagnostic command while reconciling 556 choices. The only ordinary choices left in this review are the three pending Zweig options. Bilberry 24bf0736 is an unexported trial. The English labels pass the actual command in the assisted Sinon fixture. All four settings match at the same time, including the map and tile attributes. The SFC-only labels and source spellings are logged for editing. The 568 uncredited Steam records that have Japanese matches produced 802 locations. Keep the frozen Damson ledger under work/bilberry. The report includes limitations for fragments and indirect calls.

Use tools.bilberry.changes on Damson alongside tools.loquat_trial.changes after the owner decides. The byte ranges are disjoint. Keep both old trials reproducible. Recheck the combined image and real timing, including the helper and field marker audits. The vote on Muse and the draw remains open. Confirm remaining implementation scope before putting together the Phase 5 checkpoint. Hardware and full routes remain deferred.

## 2026-12-27 — Sloe, map triggers and the voyage home

[Ship and first credit, spoilers](work/sloe/index.html) · [Scope and handoffs](docs/sloe.md) · [21 tests](work/sloe/tests.log). One agent. Damson remains staged. The 23 Abyss and 76 epilogue records and 162 Citron markers passed on Damson. From the last part of AE4, two Mesen runs made the same 132 requests. All 4,871 English panel pixels matched. The first credit started 30 frames earlier. No new translation credit. At review the goal counters read 68,058,513 tokens and 182,529 seconds, up 242,315 tokens and 22m 16s since Damson including Loquat and the requested progress comparison.

The new field_triggers check follows 28 movement calls and 16 zone commands. Only dream inventory 572 has literal glyphs among their native descendants. The Loquat trial removes that residual. Retain the trial separately pending both decisions. Continue with the remaining Phase 5 source reconciliation on Damson. See work/sloe/candidates.py for uncredited Japanese matches. Many are duplicates, unvoiced fragments or shared choices. Check against installed wording, including 984/985, 6E3/6E4, 636/63B and the recruitment prompt. Exclude the dormant 48E/48F invitation from playable counts. Keep track of scope outside direct calls and the irregular triples before closing the phase.

## 2026-12-27 — Loquat trial and progress review

[Branch audit and open decisions](docs/loquat.md) · [18 comparisons](work/loquat/index.html) · [4 trial tests](work/loquat/tests.log) · [31 shared tests](work/loquat/regression.log) · [3 progress tests](work/loquat/progress.log). Verified local links in the dashboard, trial report and timing playback. No new release. Damson remains the parent with 3,006 Steam entries across 1,217 scripts. The recent comparison now displays 4.9% of the earlier rate instead of rounding it to zero. Four new records and English in 17 more scripts over the last three builds reflect repeated dialogue.

Trial 7d4b51e7 combines the two pending experiments on Damson. Keep it separate until the owner decides on the dream hold and tournament draw variation. The in-memory IPS round trip passed. Mesen checked 70,148 candidates across 1,273 scripts. The ten scripts retaining native glyphs match the Damson list. See tools.field_branches.verify for speaker and helper checks. Continue with ending triggers, indirect entries and overlooked alternate branches on tools.story_images.DAMSON. Do not infer completion from first-passage coverage.

## 2026-12-27 — Damson, pub replies and numbered events

[45 paired screenshots](work/damson/index.html#scenes) · [Map and field audit](docs/damson.md) · [5 focused tests](work/damson/layout.log) · [38 shared tests](work/damson/shared.log) · [3 progress tests](work/damson/progress.log) · [Progress](work/cumin/progress.html#pace). The Japanese v1.1 IPS 5dad8a84 reproduces the staged 8 MiB image f3169b9b. Both reports passed local link checks.

Found fifteen more routes to B32 by including native scripts. One calls 49E first. The original Myules branch was already English. Apply its two long Steam replies in all fifteen and retain Tatyana’s centered short reply. The first layout wrapped the border at the right edge. All revised outlines fit and preserve the tips. Snes9x compared 9,960 frames from an assisted Myules checkpoint. Local scenery needs Phase 7 coverage. Reserve the fifteen new spans in bank 46 per the current selector and survey. Mesen checked 69,868 candidate font addresses across 1,265 field scripts. The native bytes in B32 are still present behind the speaker gates.

One agent. At staging 67,816,198 goal tokens and 181,193 seconds. The interval used 167,904 tokens over 16m 52s with 15 additional scripts and zero new records. The 74 builds since Chamomile used 10,282,637 tokens in 17h 19m 29s. Phase 5 added 1,551 records across 651 more scripts in 8h 01m 49s active. The elapsed rate is 190 per hour. The latest 66m 37s averaged 18 new records per hour. The 80% Phase 5 and 85% overall estimates revise the prior forecast based on scope. Of 1,198 original scripts with lettering outside the two series, nine irregular triples and helper range, 1,188 have at least one credited passage. See docs/damson.md for the four numeric interactions. Keep a substantial allowance for partial scripts and indirect calls. Do not equate record presence with completion.

Continue from tools.story_images.DAMSON. Reconcile helpers by combining original calls (including native callers absent from the replacement scan) with field_inventory.scan(cart,references=refs). Cover 469/472, 48E/48F, 490/492, 4B1, 553 and BE0. Confirm 532 and 8F9 jump past their Japanese via the old redirects. Validate the reported inline cases 085/086/088, 0BD, 4DC and 6AA. Include 4F6 price digits and 852 punctuation as special cases. The two remaining playable trials are 572 (tools.foxglove_items, find fresh space) and 5CC/5D0 (tools.duke). Keep them separate pending owner decisions about reading time and draw variance. Rebase them onto the current parent for a combined candidate and focused checks. The main progress report’s five nearby matches are the dormant 48E/48F invitation and the pending 5CC choices. Check ending triggers, indirect entries and unresolved material before closing Phase 5.

## 2026-12-27 — Medlar, two missing passages inside English events

[16 comparisons](work/medlar/index.html#scenes) · [Verification](docs/medlar.md) · [35 focused tests](work/medlar/tests.log) · [3 report tests](work/medlar/progress.log) · [Speed](work/cumin/progress.html#pace). The staged Japanese v1.1 IPS 50fbb9ad reproduces the private 8 MiB image a25b8736. Both reports passed local link checks.

Steam 46151 and 47110 bring the total to 3,006 records in 1,202 scripts. On two assisted Mesen paths, Leonid’s additional pause takes 32 more frames and preserves quest flags. The Snes9x forest replays match across 8,587 paired frames for Julian and assisted Monika, excluding the documented rendering and helper state. Reserve 61:3FB0–4110, 61:4118–4122, the former 4E3 copy at 42:7E3D and the call in 49F at 75:772E. See docs/medlar.md for the 1,250-script scan. Ten events retain native glyphs. The inventory includes skipped replies and deliberate price digits.

One agent. At staging 67,648,294 goal tokens and 180,181 seconds. This interval used 164,928 tokens over 14m 21s. The 73 builds since Chamomile used 10,114,733 tokens over 17h 02m 37s. Phase 5 added 1,551 records in 636 additional scripts over 7h 44m 57s active. The elapsed rate is 196 per hour versus 94 earlier. The most recent 62m 40s averaged 27 per hour. Estimate unchanged at 46% story and 71.4% overall.

Continue from tools.story_images.MEDLAR. Prioritize 572, 5CC, 5D0 and their helpers as a group. Review B32 through 4D0, and the other residuals listed in docs/medlar.md. Check the actual actor reader for the numbered entries in map 068 and the high IDs before revising coverage. The preliminary work/field-audit/survey.log is a lead only. Keep the tournament and dream trials separate until owner decisions.

## 2026-12-27 — Persimmon, Godwin’s forces and Julian’s summons

[8 comparisons](work/persimmon/index.html#scenes) · [Verification](docs/persimmon.md) · [39 tests](work/persimmon/tests.log) · [3 progress tests](work/persimmon/progress.log) · [Speed](work/cumin/progress.html#pace). The staged Japanese v1.1 IPS 47a0ba77 reproduces the 8 MiB private ROM 9f151957. Both reports passed local link checks.

Steam 62067 and 72987 add two records in two scripts. The two-page Sitrep changed combat on all four schedules when placed in 85D on Citron. Redirecting the third option at FC:3282 to 977 isolates selection from combat entry. One new blank and two trailing intra-block spaces keep all 3,885 foreground pixels and match Citron’s battle timing across the four sampled schedules. All 35,770 combat samples agree, including victory on the 39,514 input and defeat on two other routes. The fourth stops at defense. The palace interviews also pass on this exact image. See the memory reservations in docs/persimmon.md.

One agent. At staging 67,483,366 goal tokens and 179,320 seconds. This interval includes the progress review and uses 224,341 tokens over 20m 24s. The 72 builds since Chamomile used 9,949,805 tokens over 16h 48m 16s. Phase 5 added 1,549 records in 636 additional scripts over 7h 30m 36s active. The elapsed rate is 202 per hour versus 94 earlier. The latest 66m 34s average 54 per hour. Estimate unchanged at 46% story and 71.4% overall.

Continue from tools.story_images.PERSIMMON. The remaining direct list outside the 119 helpers and 793 three-character entries is 085, 086, 088, 0BD, 48F, 4DC, 572, 5CC, 5D0, 6AA. Confirm previous coverage of 6AA and 48F. Check remaining callers and partial translations in a single pass, including indirect uses, numbered exceptions and the old 4D0 and B32 path. Keep the tournament and dream trials separate until their owner decisions. The speed review and trial entry below are historical.

## 2026-12-27 — Citron speed review and palace trial

The [comparison](work/cumin/progress.html#pace) uses the published Citron figures. The [new inventory](work/cumin/progress.html#inventory) partitions all 3,072 original slots. English reached 650 additional scripts with direct lettering since Chamomile. Of 924 without credit, 784 fit two numerical series (offsets FA and 6B7), 119 are in the B74 and higher helper range, nine are other triples and 12 require separate review. The count alone cannot measure missing dialogue. [Cumin Sisters](docs/cumin-sisters.md) explains the dormant 48F branch, [Parsley](docs/parsley-pub.md) the silent BE0 calls. Recheck the remaining partials, indirect calls and menu paths. The report and field tests passed, all local report links resolved and Citron IPS reproduced the staged ROM.

The unshipped [B60](work/persimmon/112fab44/B60/trial/stock/t80200.png) and [B61](work/persimmon/112fab44/B61/trial/stock/t80200.png) scenes use tools/persimmon_scene.py on Citron. Steam 72987 uses Julian as NPC slot 00 on the Mikhail and Monika branches. The single Bold row retains the pause and remaining 29 bytes. Both 8,798-frame comparisons passed, including the five original name lookup frames with different call depth. The following interview screenshots match at 80,600 and 80,700. See [tests](work/persimmon/focused.log). Batch this with the next checkpoint. Keep Citron as the parent and keep trial 112fab44 out of coverage until staging. Continue the 85D investigation below.

## 2026-12-26 — Citron, Kyrdlund and the closing party screens

[22 comparisons](work/citron/index.html#scenes) · [Verification](docs/citron.md) · [5 scene tests](work/citron/tests.log) · [34 shared tests](work/citron/regression.log) · [3 progress tests](work/citron/progress.log) · [Speed](work/cumin/progress.html#pace). The private 8 MiB image 8bd6975f matches the Japanese v1.1 IPS b3f9bf0f. Both reports passed local link checks.

Actor lists across 662 map records bind 001 to Kyrdlund and 0AE to the Matriarch Mausoleum. The old narrow preset broke the inherited 003–007 layouts. Use the wide preset before the two random branches. The 6AA butterfly ending is already incorporated in Vervain. AE6–AF1 call B1E through B2B between the epilogues and credits. Added 16 records in 16 scripts plus seven name-only callers. The 22 paired scenes cover 25 English screens and 57,701 text pixels. The two longest weapon labels omit Lvl. Keep the 513-frame final hold. The staff harness now locates the fade from AF1’s end on both images and captured an identical first card. All 18,117 FD probes passed. Reserve the bank 49 paths in docs/citron.md.

Estimate 46% story and 71.4% overall. One agent. At staging 67,259,025 goal tokens and 178,096 seconds. This interval used 163,718 tokens in 15m 00s. The 71 builds since Chamomile used 9,725,464 tokens over 16h 27m 52s. Phase 5 added 1,547 records across 634 additional scripts in 7h 10m 12s active. The elapsed rate is 211 per hour versus 94 before the pivot. The latest 60m 30s averaged 84 per hour and 130 per million goal tokens.

Continue from `tools.story_images.CITRON`. B70 still has the original Japanese at FC:D80C. B60 and B61 retain the call. Match Steam 72987 and verify the actual summons before the B71 interview using the Chicory checkpoint. For 85D review the conditional jump in AAC and 85C and docs/army-sitrep.md. The optional report is a field script ahead of army entry. The previous timing experiment changed soldier positions under early input. Pending owner decisions cover the tournament draw and dream inventory reading time. Port either approved trial to free banks on the current parent. Do not reuse occupied Zweig price storage for the old dream item trial. Audit the remaining helper callers and earlier partials in docs/plum.md.

## 2026-12-26 — Fig, shared treasure and locked doors

[30 comparisons](work/fig/index.html#scenes) · [Verification](docs/fig.md) · [5 treasure tests](work/fig/tests.log) · [34 shared tests](work/fig/regression.log) · [3 progress tests](work/fig/progress.log) · [Speed](work/cumin/progress.html#pace). The Japanese v1.1 patch c8e83a45 reproduces the private 8 MiB image 736d07e4. Both reports passed local link checks.

Eleven new scripts cover 64 versions. The Silver Glove already accounted for four of the 12 Steam records. The first small window split Dragon Scale Shield. The wide version matched all 22,393 text pixels. All 30 paired scenes preserved quest flags, bags, money and manual advances. The Willguard refusal returns directly while success resumes the calling event. The new FD extension passed 14,062 CPU probes. Reserve the bank 49 spans and 75:F61E in docs/fig.md. Review singular money and articles later.

Estimate 45% story and 71% overall. One agent. At staging 67,095,307 goal tokens and 177,196 seconds. This interval used 152,049 tokens in 12m 56s. The 70 builds since Chamomile used 9,561,746 tokens over 16h 12m 52s. Phase 5 added 1,531 records across 618 additional scripts in 6h 55m 12s active. The elapsed rate is 217 per hour versus 94 before the pivot. The latest 55m 31s averaged 107 per hour and 164 per million goal tokens. The last three builds averaged 91 per hour.

Continue from `tools.story_images.FIG`. The [script scan](work/fig/open) has 940 uncredited entries with glyphs. Of those, 793 look like three-digit labels in the cartridge alphabet. 784 follow two consistent index offsets. Of the 147 others, 120 are at B70 or above. Check callers and remaining partial scripts before revising estimates. Include indirect text, 001 town introductions, 0AE, 6AA, 85D and the B1E group. Keep the tournament and dream trials separate.

## 2026-12-26 — Plum, the night attack and Pidona smiths

[37 comparisons](work/plum/index.html#scenes) · [Verification](docs/plum.md) · [5 workshop and night watch tests](work/plum/tests.log) · [43 shared tests](work/plum/regression.log) · [3 progress tests](work/plum/progress.log) · [Speed](work/cumin/progress.html#pace). Japanese v1.1 IPS 509536ed reproduces the private 8 MiB image 3ad1e0e3. Both reports passed local link checks.

34 new Steam records across 24 events. The 30 paired Mesen cases check 66 English screens with 74,567 text pixels. The first menu trial used a value where the comparison command expected a pointer. The next one worked but added 177 frames on the later armor list. The guarded lookup cut this to 15 and passed 3,096 probes. Preserve the native A77 and A8F selection tables. See docs/plum.md for the earlier byte matches, scope, real-map checks and outstanding caller audit. Keep 6B:CE00–CF17 and the branch at 6B:0F3D reserved.

Estimate 45% story and 71.0% overall. One agent. At staging 66,943,258 goal tokens and 176,420 seconds. This interval used 175,832 tokens in 17m 52s. The 69 builds since Chamomile used 9,409,697 tokens over 15h 59m 56s. Phase 5 added 1,523 records across 607 additional scripts in 6h 42m 16s active. Elapsed pace 222 per hour versus 94 before the pivot. The latest 56m 50s averaged 126 per hour and 187 per million tokens.

Continue from `tools.story_images.PLUM`. The [native scan](work/plum/open) leaves 951 uncredited entries containing glyphs. Most appear to be three-glyph index placeholders or shared endings. Establish the actual remaining inventory, including indirect calls outside the script table. Prioritize 801 and 802 with B4E–B56, the door at 451 and the treasure events 695–697. The Silver Glove script at 56B already bypasses 801. Check general map rewards and town name handling. Keep the tournament and dream item trials separate and review 85D against docs/army-sitrep.md.

## 2026-12-26 — Apricot, the Masquerade, Frostburg, Gwayne and the Grail

[43 comparisons](work/apricot/index.html#scenes) · [Verification](docs/apricot.md) · [5 scene tests](work/apricot/tests.log) · [28 shared tests](work/apricot/regression.log) · [Progress checks](work/apricot/progress.log) · [Speed](work/cumin/progress.html#pace). Japanese v1.1 IPS 2b5b2f0a reproduces the private 8 MiB image a18e1ebf. Both reports passed local link checks.

All four events already had some English. Of 31 Steam records, 27 are new. Checked 98 English screens with 104,840 text pixels plus Gwayne’s entrance and first command against Kiwi. Preserve the full 17 4D animation, all three Grail outcomes and the B59 bounds. An early timing pass left Katarina’s realization visible for only 26 frames. Added 67 frames and checked all three name lengths. The first export lacked its documentation link. Repeated publication with the verification notes in place and verified the staged patch again.

Estimate 44% story and 70.6% overall. One agent. At staging 66,767,426 goal tokens and 175,348 seconds. This interval used 160,026 tokens in 14m 39s. The 68 builds since Chamomile used 9,233,865 tokens over 15h 42m 04s. Phase 5 added 1,489 records across 583 additional scripts in 6h 24m 24s active. Elapsed pace 227 per hour versus 94 before the pivot. The last 61m 59s averaged 118 per hour and 173 per million tokens. Longer records averaged 54 per hour in that interval versus 39 before the pivot.

Continue from `tools.story_images.APRICOT`. Check 469, 490, 492, 4F6, 553 and B32 from [the residual byte scan](work/apricot/scan.log) for reachable text before counting them. B59 retains skipped text and 48E retains a dormant invitation. Group compatible work and check the Vanguard scenes and Pidona workshop next. Keep the tournament and dream item trials separate.

## 2026-12-26 — Kiwi, fusion scrolls, family conversations and trade

[48 screen pairs](work/kiwi/index.html#scenes) · [Verification](docs/kiwi.md) · [5 scroll tests](work/kiwi/tests.log) · [28 shared tests](work/kiwi/regression.log) · [Progress checks](work/kiwi/progress.log) · [Speed](work/cumin/progress.html#pace). Japanese v1.1 IPS 855f1ed7 reproduces the private 8 MiB image 4a116c3e.

14 scripts contain 34 records including four previously counted across 487 and 722. All 69 variants passed offline. The 30 paired Mesen fixtures include 59 screens, 64,749 text pixels, four selections, eight scroll reveals and three payment checks. The first trial caught an overwritten reply and a missing newline in Ake. The second trial exposed an incorrect speaker skip after changing the scroll break. Compile the final page transitions before calculating skips. Check both family scenes, the dream, rest transitions and quest routes on their actual maps in Phase 7.

Estimate 43% story and 70.2% overall. One agent. At staging 66,607,400 goal tokens and 174,469 seconds. This interval used 115,887 tokens in 10m 03s. The 67 builds since Chamomile used 9,073,839 tokens over 15h 27m 25s. Phase 5 added 1,462 records across 583 additional scripts in 6h 09m 45s active. Elapsed pace 232 records per hour versus 94 before the pivot. The latest 63m 39s averaged 132 per hour and 203 per million tokens.

Continue from `tools.story_images.KIWI`. 151,984 field bytes remain with a largest span of 2,584 bytes. The 48E invitation and 48F are dormant per docs/cumin-sisters.md. Check the remaining Japanese in 097 and 6E6, then audit earlier partial scripts and shared helpers. Use `work/field-next/open.py` with the current parent for original spans. Many untouched three-glyph entries resemble numeric placeholders. Do not count them as dialogue without checking. Keep the tournament and dream item trials separate.

## 2026-12-26 — Lychee, Loanne and the merchant rewards

[35 comparisons](work/lychee/index.html#scenes) · [Verification](docs/lychee.md) · [4 campaign tests](work/lychee/tests.log) · [30 shared tests](work/lychee/regression2.log) · [Progress checks](work/lychee/progress2.log) · [Speed](work/cumin/progress.html#pace). The Japanese v1.1 IPS 5d1c36f9 reproduces the private 8 MiB image cf4ff8fe.

28 new Steam records in 20 scripts. The 25 paired Mesen cases check 51 screens, nine reports through Orders, all three officer selections, the treaty and three payments. Inspect the battle maps and quest paths in Phase 7. Opening eight more field banks required a longer CPU sweep. It passed 398,856 probes with synthetic markers and the real build. Both earlier event replays kept the same trace and text. A regression caught a less precise missing-reader diagnostic and the report still expected four small candidates after three were translated. Restored the diagnostic and fixed the singular queue labels.

Estimate 42% story and 69.8% overall. One agent. At staging 66,491,513 goal tokens and 173,866 seconds. This interval used 183,305 tokens in 14m 16s. The 66 builds since Chamomile used 8,957,952 tokens over 15h 17m 22s. Phase 5 added 1,432 records across 571 additional scripts in 5h 59m 42s of active work. The patch rate is 233 records per hour versus 94 before the pivot. Oak to Lychee averaged 116 per hour and 180 per million tokens. Group compatible scenes to reduce repeated staging and report costs.

Continue from `tools.story_images.LYCHEE`. 158,632 bytes remain with a largest span of 2,584 bytes. Check 487, 48E, 48F and 722 against the remaster using `work/field-extra/see.py`. The nearby-match queue is a subset of the outstanding scenes. Keep the separate tournament and dream item trials out of the main build.

## 2026-12-26 — Papaya, Maximus’s tower

[32 screen pairs](work/papaya/index.html#scenes) · [Verification](docs/papaya.md) · [6 tower tests](work/papaya/tests.log) · [25 shared tests](work/papaya/regression.log) · [3 progress tests](work/papaya/progress.log) · [Pace](work/cumin/progress.html#recent). The Japanese v1.1 IPS 711f674d reproduces the private 8 MiB image eb7ceb24. Both reports passed local link checks.

Nine scripts cover 26 Steam records. Only 74999 and its script 057 had credit before. All 336 leader and companion combinations passed offline. The 29 paired Mesen fixtures cover 165 English screens, 271,180 text pixels, two menus, all eight confrontations, 13 name cases and both outcomes of the five item grants. The map transfer, fall animation and battle remain for Phase 7. Check the late companion names in motion, particularly slots 33–41.

Estimate 42% story and 69.8% overall. One agent. At staging 66,308,208 goal tokens and 173,010 seconds. This interval used 139,592 tokens in 14m 31s. The 65 builds since Chamomile used 8,774,647 tokens over 15h 03m 06s. Phase 5 added 1,404 records across 551 additional scripts in 5h 45m 26s of active work. The patch rate is 238 records per hour versus 94 before the pivot.

Continue from `tools.story_images.PAPAYA`. The field survey has 16,040 free bytes in fragments no larger than 488 bytes. Address contiguous storage for the next long scenes using the existing Harebell reader and checks. See `work/papaya/map.py` for a first mirror comparison. Exclude occupied banks, old allocations, reserves and potential references. Keep the separate tournament and dream item trials out of the main build.

## 2026-12-26 — Guava, Ake and Tatyana

[25 screen pairs](work/guava/index.html#scenes) · [Verification](docs/guava.md) · [13 regression tests](work/guava/tests.log) · [3 progress tests](work/guava/progress.log) · [Speed and the latest hour](work/cumin/progress.html#recent). All passed. The Japanese v1.1 IPS 312875c3 reproduces the private 8 MiB image f878e1e0. Both reports passed local link checks.

Seven scripts add 12 distinct Steam records. All 24 variants appeared in 41 checked screens across 19 paired Mesen cases with 35,589 text pixels and five selections. Six account comparisons cover the Root of Life trade. All eight aliases matched the recruited character, and both Ryblov exits removed her. The unforced draw gave Sherbert on each build. Check the real map entrances and the 8E7 caller in Phase 7.

Estimate 41% story and 69.4% overall. One agent. At staging 66,168,616 goal tokens and 172,139 seconds. This interval used 105,885 tokens in 8m 52s. The 64 builds since Chamomile used 8,635,055 tokens over 14h 48m 35s. Phase 5 added 1,379 records across 543 additional scripts in 5h 30m 55s of active work. By patch timestamps the rate is 244 records per hour against 94 before the pivot. Hickory through Guava added 152 in 1h 01m 31s, including 56 with ten or more words. Group compatible work into larger checkpoints to reduce repeated build and reporting costs.

Continue from `tools.story_images.GUAVA`. Check the Maximus tower switches 05C and 05D against 75344–75888, the partial 057, then 05F–062, 068 and 06A. Keep the separate tournament and dream item trials out of the main build.

## 2026-12-26 — Marula, admission, treasure and mountain camp

[27 screen pairs](work/marula/index.html#scenes) · [Verification](docs/marula.md) · [11 regression tests](work/marula/tests.log) · [3 progress tests](work/marula/progress.log) · [Speed comparison](work/cumin/progress.html#pace). All passed. The Japanese v1.1 IPS f71e5303 reproduces the staged private 8 MiB image 859d736e. Both reports have working local links.

The twelve scripts cover 24 records including 20 new ones. The 8F1 and 8F2 openings were already in English and the existing 884 uses the same 18441 text as the new 8F5. All 32 variants passed the script checks. Twenty paired Mesen cases cover 39 screens, 33,396 text pixels and nine selections. All seven wallet and inventory comparisons passed, including the precise charge with ten aurums and the failure to receive the Dolphin Figurine with a full inventory. The mountain menu still has its prompt above both choices. Check the actual maps, audience staging, encounter and movement in Phase 7.

Estimate 41% story and 69.4% overall. One agent. At staging 66,062,731 goal tokens and 171,607 seconds. This interval used 66,143 tokens in 7m 44s. The 63 builds since Chamomile used 8,529,170 tokens over 14h 39m 43s. Phase 5 added 1,367 records across 536 additional scripts in 5h 22m 03s of active work. The patch rate is 248 records per elapsed hour against 94 before the pivot.

Continue from `tools.story_images.MARULA`. Check Ake trade scripts 6B3 and 6B4 with 41920–41984. The 4100FEE8 command appears to set Root of Life and Twig of Life. Compare account bytes across no item, refusal, exchange and capacity failure. The seven translated butterfly callers already include the suffix from 6AA. Then group Tatyana’s catch, alias, party and hometown branches 8D1, 8D2, 8E7, 70E, 70F with 17955, 17966, 17980, 18210, 46847 and 46883. Check the third meeting and earlier recruitment work for existing handlers. The Maximus switches and further shared scripts remain. Keep the separate tournament and dream item trials out of the main build.

## 2026-12-26 — Acorn, reunion and Pidona ruins

[29 screen pairs](work/acorn/index.html#scenes) · [Verification](docs/acorn.md) · [17 regression tests](work/acorn/tests.log) · [3 progress tests](work/acorn/progress.log) · [Speed comparison](work/cumin/progress.html#pace). All passed. The Japanese v1.1 IPS 85c01e0b reproduces the staged private 8 MiB image 07804256. Both reports have working local links.

Nine scripts add 25 records including ten choices. All 58 variants passed the static checks. The 22 paired Mesen runs include 11 selections and 64,840 text pixels in 55 checked screens. Resolve the 08C overlap by preserving Katarina’s transfer to 00ED and removing the unintended glyph before the name on other paths. Steam’s missing W and the transposition in Monika’s tale are logged for editing. The inn and Alloces tests bypass only their map commands. Verify the real locations and party changes in Phase 7.

The estimate remains 40% story and 69% overall. One agent. At staging 65,996,588 goal tokens and 171,143 seconds. This interval used 77,477 tokens in 8m 16s. The 62 builds since Chamomile used 8,463,027 tokens over 14h 31m 59s. Phase 5 added 1,347 records across 526 more scripts in 5h 14m 19s of active work. The patch rate is 250 records per elapsed hour against 94 before the pivot.

Continue from `tools.story_images.ACORN`. Cover the Show of Wonders sign, entrance and ticket payment in 8ED–8F0 and 8F5, then the audience reactions in the partially translated 8F1 and 8F2. Check 8F7 and related branches. Compare Steam 18247–18441. Record 18441 is already counted for 884 in Sequoia. The 8F5 copy has its own script. Verify both sites and count a reused record only once. The candidate scan can miss repeats. Check callers for later work on Tatyana, Maximus, fairy trades and the remaining shared scripts. Keep the separate tournament and dream item trials out of the main build.

## 2026-12-26 — Pecan, palace and castle dialogue

[17 screen pairs](work/pecan/index.html#scenes) · [Verification](docs/pecan.md) · [9 regression tests](work/pecan/tests.log) · [3 progress tests](work/pecan/progress.log) · [Speed comparison](work/cumin/progress.html#pace). All passed. The Japanese v1.1 IPS fd63476d reproduces the staged private 8 MiB image cf48cc3e. Both reports have working local links.

The 11 new Steam records across nine scripts cover Monika’s visit, the palace guard, advice, the door at Castle Leonid, the Holy Grail, Nora’s departure and the ring prompt. All 13 variants appear in 22 English screens with 16,439 matching text pixels. Thirteen paired Mesen runs use the opening room. Nora’s longer automatic hold leaves her second timer and both quest writes unchanged. Check the real entrances, item and party changes during Phase 7. The four earlier speaker hooks at 43D, 452, 453 and 494 remain installed. The invitation in 48E and 48F is unreachable in the original. See [Pecan](docs/pecan.md).

The estimate remains 40% story and 69% overall. One agent. At staging 65,919,111 goal tokens and 170,647 seconds. This interval used 99,493 tokens in 8m 52s. The 61 builds since Chamomile used 8,385,550 tokens over 14h 23m 43s. Phase 5 added 1,322 records across 517 more scripts in 5h 06m 03s of active work. Elapsed patch rate 252 records per hour against 94 before the pivot. For records with at least ten words, 96 per hour against 39. The last three builds averaged 170 per hour.

Continue from `tools.story_images.PECAN`. Group the remaining Pidona scenes 581, 588 and 590 with the related branches and check the dialogue after the shipwreck in 08C. The lists in work/pecan/early.txt and remaining.txt find unaltered native bytes without selectors. These include placeholders, unused text and shared helpers. Check the actual callers. Audit partial translations and other script banks separately. Keep the tournament and dream item trials separate.

## 2026-12-26 — Oak, Monika’s wedding and the palace

[72 screen pairs](work/oak/index.html#scenes) · [Verification](docs/oak.md) · [10 regression tests](work/oak/tests.log) · [3 progress tests](work/oak/progress.log) · [Pace](work/cumin/progress.html#pace). All passed. The staged Japanese v1.1 IPS 3926ffe2 reproduced the private 8 MiB ROM de4ec279. Checked both reports and their links.

The 13 scripts 424, 426, 428 and 42F–438 cover 52 Steam records. Only 51245 was already present. The A4D helper returns before the first audience transfer. The Duke’s second reminiscence has its own manual pause and the prior windows close in the dark. The shared 431 reply retains its affinity gate. A Julian leader receives the live name. His name stays fixed for Monika. All 55 variants appear in 151 English screens with 206,302 matching text pixels. The 24 paired Mesen cases cover nine menu selections, the two hairstyles and two return visits. Only the two map changes in 424 are bypassed. Check the real maps, actors, recruitment and voyage during Phase 7.

After adding 51 records and 12 additional scripts including both sides of the wedding decision, estimate 40% story and 69% overall. One agent. At staging 65,819,618 goal tokens and 170,115 seconds. This interval used 91,892 tokens in 11m 15s. The 60 builds since Chamomile used 8,286,057 tokens over 14h 14m 51s. Phase 5 added 1,311 records across 508 additional scripts in 4h 57m 11s of active work. Elapsed patch rate 257 records per hour against 94 before the pivot.

Continue from `tools.story_images.OAK`. Group the remaining Loanne interactions in 419, 421, 43D, 452, 453, 458 and 476 with the gate at 494. Inspect the callers and original roles. The apparent text in 441 and 442 is only a pause after 444 and 445. Ellen’s 48E and 48F have a separate two-choice exchange after the earlier [Julian plans](docs/chervil-julian.md) work. Preserve his live name and check 50534–50588. The largest remaining field run is 1,648 bytes. Reuse the small runs and check space before large new scenes.

## 2026-12-26 — Walnut, Paul in the bandit hideout

[35 screen pairs](work/walnut/index.html#scenes) · [Verification](docs/walnut.md) · [9 regression tests](work/walnut/tests.log) · [3 progress tests](work/walnut/progress.log) · [Pace](work/cumin/progress.html#pace). All passed. Japanese v1.1 IPS 78c9a43c reproduced the private 8 MiB ROM 732b1b96. Checked the local links of both reports.

Added 15 records across 041, 042 and 047–04A. Event 041 preserves the party comparison before the two English sentences. Both 047 and 048 call the same new A4B speech helper. The compiler checks 41 variants and 48 pages. The 14 paired Mesen runs compare 26 variants, 58 screens and 78,167 text pixels, with matching flags and delays. The fixture skips transfers 1140 and 1002. Recruitment, departure and map travel are checked to their handoffs. Follow them through in Phase 7. See the [layout comparison](docs/spacing-review.md) for the move to two fixed windows.

The linked Kyrdlund and hideout work since Locust added 67 records and 17 scripts. Estimate 39% story and 68.6% overall. One agent. At staging 65,727,726 goal tokens and 169,440 seconds. This interval used 61,545 tokens in 7m 08s. The 59 builds since Chamomile used 8,194,165 tokens over 14h 03m 36s. Phase 5 added 1,260 records in 496 additional scripts over 4h 45m 56s of active work. Elapsed patch rate 257 per hour against 94 before the pivot.

Continue from `tools.story_images.WALNUT`. The next related group is Monika’s wedding and palace scenes around 426, 428, 42F–438. Start with 430–431. Julian’s side of the escape is already translated in 43C by `tools.larkspur_quarters`. Compare the Steam sources at 51810–51901, the live name requirements and the two outcomes. The 425 and 427 callers are partly or wholly translated. Keep the original party and map controls. Use `tools.field_voices.directory` for banked groups and continue assisted tests for branches.

## 2026-12-26 — Mulberry, Nina after the rat battle

[43 screen pairs](work/mulberry/index.html#scenes) · [Verification](docs/mulberry.md) · [8 regression tests](work/mulberry/tests.log) · [3 progress tests](work/mulberry/progress.log) · [Pace](work/cumin/progress.html#pace). All passed. The staged Japanese v1.1 IPS c1120ee6 reproduced the private 8 MiB ROM ea54f1d8. Both reports passed the local link check.

The four events 00E, 011, 012 and 019 contain 19 records, including the previously translated 42461. The new scripts add Nina’s answers about Paul, the farewell and the rat battle aftermath. The ending uses two helper scripts A47 and A49. All 59 variants appeared across 234 screens and 455,909 matching text pixels. The 24 paired Mesen tests use the opening room, supply the battle result and skip local jumps. Retreat and both victory branches agree on quest bytes. Delaying input by 120 frames leaves all four lines visible for Katarina. Check the actual battle, movements and return to the village during Phase 7.

Estimate 38% story and 68.2% overall. One agent. At staging 65,666,181 goal tokens and 169,012 seconds. This interval used 96,348 tokens in 9m 24s. The 58 builds since Chamomile used 8,132,620 tokens over 13h 56m 28s. Phase 5 added 1,245 records and 490 scripts in 4h 38m 48s of active work. Elapsed patch rate 260 per hour against 94 before the pivot.

Continue from `tools.story_images.MULBERRY`. Group Paul’s bandit events 041–042 and 047–04A. Steam 73700/73706 depends on party size and voice. Keep the conditional rescue and recruitment code intact. At 047 and 048 the closing BDA speech is 37625, and 048 starts with 37940. Check 74124 and 74158 against 049 and 04A. The existing field banks have 42,856 bytes in free runs, largest 3,432. Use the smaller runs where possible. Keep the Phase 5 pace focused on translation and test representative cases.

## 2026-12-26 — Hickory, Kyrdlund and Nina

[56 screen pairs](work/hickory/index.html#scenes) · [Verification](docs/hickory.md) · [14 regression tests](work/hickory/tests.log) · [3 progress tests](work/hickory/progress.log) · [Speed comparison](work/cumin/progress.html#pace). All passed. The staged Japanese v1.1 IPS 1b898ac4 reproduces the private 8 MiB ROM c889234c. Checked the local links in both reports.

The 34 new Steam records in 01B–022 include the mayor, rats, retreat and Nina’s rescue. All 15 speaker selectors checked for eight protagonists. The 18 assisted Mesen pairs cover all four combinations of knowing Nina and Paul. They match on quest bytes and timed beats. All 158 screens matched 162,650 text pixels. The Lua fixture bypasses two local jumps in the opening room only. Check the actual cave route and battle in Phase 7.

Estimate 38% story and 68.2% overall. One agent. At staging 65,569,833 goal tokens and 168,448 seconds. The interval used 110,241 tokens over 10m 36s. The 57 builds since Chamomile used 8,036,272 tokens in 13h 47m 04s. Phase 5 added 1,227 records in 487 additional scripts over 4h 29m 24s of active work. Elapsed patch rate 265 per hour against 94 before the pivot. The latest three builds averaged 168 per hour including 96 longer records per hour.

Continue from `tools.story_images.HICKORY`. Check 019 after the rats, the missing mayor reply in 00E and related Kyrdlund conversations. Reuse the cave speaker checks and keep the battle controls intact. Review map jumps in the fixture only. Look for compatible Paul scenes to group with this work.

## 2026-12-26 — Locust, Khalid and Fatima

[53 screen pairs](work/locust/index.html#scenes) · [Verification](docs/locust.md) · [17 regression tests](work/locust/tests.log) · [3 progress tests](work/locust/progress.log) · [Pace](work/cumin/progress.html#pace). All passed. Applied the Japanese v1.1 IPS 5f314d9a to reproduce the staged private 8 MiB image ef6c73fb. Checked both reports and their local links.

All 28 records of Khalid’s tavern scene and outdoor memory in 847 use the approved Bold reader. The bank 61 script replaces the partially translated selector and keeps the earlier data untouched. No hooks from the experimental tavern reader were needed. The three paired cold Mesen runs typed the default or edited names by controller, exercised all 27 manual pauses and reached 84A with identical party, inventory, map, coordinates and flags. Luna waited an extra 100 frames on each of Fatima’s last four pages. Rechecked 70D and 760 with four assisted pairs. In total 152 exact screens and 172,770 pixels. Check later campaign timing in Phase 7.

Locust adds 22 new Steam records in 847 and six in 70D. With 65 additions since Snowberry and the full memory now playable, estimate 38% for story and quests and 68.2% overall. One agent. At staging 65,459,592 goal tokens and 167,812 seconds. This interval used 63,019 tokens in 7m 32s. The 56 builds since Chamomile used 7,926,031 tokens in 13h 36m 28s. Phase 5 added 1,193 records across 479 additional scripts in 4h 18m 48s of active time. The elapsed patch rate is 268 records per hour versus 94 before the pivot.

Continue from `tools.story_images.LOCUST`. Next, group the Kyrdlund cave and Nina scenes around 01B–022, including the mayor, the locked door and the two Paul branches. Check Steam 43173–43900, the party predicate in B74 and the separate closing replies. Use the existing A9 speech helpers and assisted room checks. Keep the original speech and map control flow.

## 2026-12-26 — Wintergreen, Johannes and Anna

[31 screen pairs](work/wintergreen/index.html#scenes) · [Verification](docs/wintergreen.md) · [18 regression tests](work/wintergreen/tests.log) · [3 progress tests](work/wintergreen/progress.log) · [Pace](work/cumin/progress.html#pace). All passed. The Japanese v1.1 IPS c5c9a6b6 reproduced the 8 MiB image 2e0b8c19. Both reports passed file and anchor checks.

75C, 75D, 75F, 988 and 989 add 13 records across four additional scripts. Retained 35685. All 29 variants appeared in 11 paired Mesen runs. Checked 99 English screens and 172,675 pixels, including both menus, all eight protagonists, nine pauses and both rescues. Sarah shares Ellen’s official wording in three replies with identical Japanese and missing Steam English tags. Logged these for editing. Verify the Aurora unlock and map transitions during Phase 7.

The Python 3.9 test loader hit its recursion limit importing the entire chain of earlier builds. Use `from .story_images import WINTERGREEN as base` and `r=checkpoint.r` for the next event compiler. The image registry keeps the existing hash check and avoids loading older compilers to read a staged image. Next, group Khalid’s Fatima memory 847 and the City of Kings rumor 70D. Reuse the verified source and approved four closing pauses in tools/marjoram_tavern.py. Use current field blocks and live names. Leave old name hooks and the experimental Fatima reader out of the playable build.

One agent. At staging 65,396,573 goal tokens and 167,360 seconds. The interval used 75,324 tokens in 8m 37s. The 55 builds since Chamomile used 7,863,012 tokens in 13h 28m 56s. Phase 5 added 1,165 records in 478 more scripts in 4h 11m 16s of active time and 2,481,389 tokens. Across elapsed patch times that is 269 records per hour versus 94 before the pivot. The estimate remains 37% for story and quests and 67.8% overall.

## 2026-12-26 — Honeydew, the fourth Abyss Gate

[36 screen pairs](work/honeydew/index.html#scenes) · [Verification](docs/honeydew.md) · [19 regression tests](work/honeydew/tests.log) · [3 progress tests](work/honeydew/progress.log) · [Pace](work/cumin/progress.html#pace). All passed. The Japanese v1.1 IPS 0e37da4f reproduces the staged 8 MiB image 63b5de33 byte for byte. Checked both reports and local links.

74D–751, 753, 754 and 756–758 add 24 distinct Steam records across ten scripts. All 25 versions appeared in 18 paired Mesen fixtures with 48 English screens and 38,695 checked pixels. Matched both party transfer cases, including a full bag. Fixed the clipped prophecy by centering it in its actual nine-column panel. Defer map choreography and complete party routes to Phase 7. Continue with Johannes in 75C–75D. Retain 35685 and the map handoff. Check the separate 35837 and 35842 rescues and the missing Sarah English tags against the original route conditions.

At staging 65,321,249 goal tokens and 166,843 seconds. One agent used 104,426 tokens in 10m 32s since Snowberry. The 54 builds since Chamomile took 13h 20m 19s and 7,787,688 tokens. Phase 5 added 1,152 records in 474 more scripts in 4h 02m 39s of active time and 2,406,065 tokens. The elapsed patch comparison is 275 records per hour versus 94 before the pivot. The most recent three builds averaged 217. The estimate stays at 37% of Phase 5 and 67.8% overall. Free space 306 GiB.

## 2026-12-26 — Snowberry, the eight epilogues and the final recital

[104 screen pairs](work/snowberry/index.html#scenes) · [Verification](docs/snowberry.md) · [20 regression tests](work/snowberry/tests.log) · [3 progress tests](work/snowberry/progress.log) · [Pace](work/cumin/progress.html#pace). Applied the private IPS 4a1ec75a to Japanese v1.1 and compared it byte for byte with the staged 8 MiB ROM 629b98e2. Checked both HTML reports and their section links.

AF2–AFF and B1B cover 76 records including two existing English replies, 81 versions and 91 timed segments. All 18 paired Mesen fixtures ran without button input after injection, loading the ending maps and returning with unchanged flags. Checked 134,301 foreground pixels, retained panels, both prestige titles and five conditional name lines. Bank 4D cannot draw live templates. The trial caught Sarah’s greeting in AF7. Moved that script to 61 and rejected live templates in the 4D allocator. Thistle had no live templates in 4D. Test actual endgame cast, music and transitions in Phase 7. Next, group the fourth gate scripts around 756–75D. Preserve the earlier live names, party transfers and preparations.

One agent. At staging 65,216,823 goal tokens and 166,211 seconds. The interval used 102,899 tokens in 13m 37s for 74 new records in 13 additional scripts. Phase 5 added 1,128 records in 464 more scripts in 3h 52m 07s and 2,301,639 tokens. The 53 builds since Chamomile used 7,683,262 tokens in 13h 09m 47s. Latest three builds averaged 172 records per elapsed hour. Across Phase 5 the rate is 281 versus 94 before the pivot. The 105 additions since Peach include the final dialogue on every protagonist’s path, lifting the story estimate to 37% and the overall estimate to 67.8%. Free space 307 GiB.

## 2026-12-26 — Thistle, the reunion in the Abyss

[43 comparisons](work/thistle/index.html) · [Verification](docs/thistle.md) · [14 regression tests](work/thistle/tests.log) · [3 progress tests](work/thistle/progress.log) · [Pace](work/cumin/progress.html#pace). Applying IPS 58b6a2c8 to Japanese v1.1 produced the staged 8 MiB ROM 3f5d33c9. Checked both HTML link sets.

A20 and A22 now cover 23 records. Two on Sarah’s route were already present. Count 21 new records and one additional script. Five voice tables bring the total to 50 versions on 62 pages. Five assisted Mesen pairs checked 94 screens, 125,870 foreground pixels and the original beats and flags. Tested live names, both BD4 forms, Khalid’s extra page and Sarah’s path. Stop before preparations. Check normal party selection, pacing and the final battle in Phase 7. The historical Heliotrope test caught a counter name collision in the report. Fixed it and reran the tests. New story milestones now share one entry in tools/project_progress.py for both timing and coverage. Next, group the remaining ending scripts and their shared controls.

One agent. At staging 65,113,924 tokens and 165,394 seconds. This interval used 77,992 goal tokens in 8m 45s. Phase 5 added 1,054 records and English in 451 more scripts over 3h 38m 30s of active work and 2,198,740 tokens. The 52 builds since Chamomile used 7,580,363 tokens in 12h 56m 10s. The latest three builds averaged 151 records per elapsed hour. Across Phase 5 the rate is 278 versus 94 before the pivot. The estimate remains 36% for story and 67.4% overall. Free space 308 GiB.

## 2026-12-26 — Bramble, Huang City and the eastern gate

[22 comparisons](work/bramble/index.html) · [Verification](docs/bramble.md) · [16 regression tests](work/bramble/tests.log) · [3 progress tests](work/bramble/progress.log) · [Pace](work/cumin/progress.html#pace). Applied the staged IPS 09483386 to Japanese v1.1 and verified the 8 MiB ROM b361b1e3. Both HTML link sets passed.

Ten new Steam records in seven more scripts. Eight scripts now contain eleven records on fourteen pages, including A16’s existing timed cry. The five live options reuse the pub roster. The early lookup loop took 253 extra frames with aliases. The shared renderer adds 5–7 frames and also works when called through A17. All five dismissals, a free slot, aliases and pub cancel matched Peach. Fifteen assisted Mesen pairs checked 37 screens and 29,767 text pixels. The rooftop fixture skips the fight. Check the real battle and return during Phase 7. Continue Phase 5 with compatible story groups around the eastern gate.

One agent. At staging 65,035,932 goal tokens and 164,869 seconds. This interval used 149,009 tokens in 14m 10s. Phase 5 added 1,033 records and English in 450 more scripts over 3h 29m 45s of active work and 2,120,748 tokens. The 51 builds since Chamomile used 7,502,371 tokens in 12h 47m 25s. The latest three builds averaged 158 records per elapsed hour. Across Phase 5 the rate is 284 versus 94 before the pivot, or 101 versus 39 for records of ten words or more. Story estimate 36%, overall 67.4%. Free space 308 GiB.

## 2026-12-26 — Peach, Bai Meiniang and Rashkuta

[74 comparisons](work/peach/index.html) · [Verification](docs/peach.md) · [31 tests](work/peach/tests.log) · [Report tests](work/peach/progress.log) · [Pace](work/cumin/progress.html#pace). Private IPS 0b5cebeb applied to Japanese v1.1 reproduces the staged 8 MiB ROM 86f7219a. Verified the files on disk and both HTML link sets.

Peach adds 48 Steam records and English in 13 more scripts. The 70 versions include 24 speaker variants and one existing 0E7 line. All 108 pages fit. The 14 assisted Mesen pairs checked 103 screens and 127,113 pixels, the original beats, flags, helmet replacement, companion selection and restoration. The Zelnam branches start at the postwar condition and the return cases stop at the map handoff. Both Rashkuta versions use the wider panel. The Young Boy’s thank-you now waits for a button like Steam. Check the actual actors, map handoffs, full bags and timing during Phase 7.

One agent. At staging 64,886,923 tokens and 164,019 seconds. This interval used 81,565 goal tokens in 8m 23s. Phase 5 added 1,023 records in 443 more scripts in 3h 15m 35s and 1,971,739 goal tokens. The 50 builds since Chamomile used 7,353,362 tokens over 12h 33m 15s. The latest three builds averaged 211 records per elapsed hour. Story estimate 36%, overall 67.4%. Free space 309 GiB.

Continue from tools.peach.read() with 2,478 records in 1,009 scripts. The 33 short matches in 20 events are a subset. See work/east/huang for A10–A1D. Confirm preexisting A16, A0F and A20 before extending this sequence. A1A contains five party names and a 31 menu. Check live names and the branch destinations before touching its party operations. The companion and speaker checks in tools/east_check.py are reusable. Keep Zweig separate pending the opponent draw decision.

## 2026-12-26 — Jacaranda, Gwayne and the Young Boy

[32 comparisons](work/jacaranda/index.html) · [Verification](docs/jacaranda.md) · [32 tests](work/jacaranda/tests.log) · [Report tests](work/jacaranda/progress.log) · [Pace](work/cumin/progress.html#pace). The private IPS 2c5623c1 applied to Japanese v1.1 reproduces the staged 8 MiB ROM 21393a78. Read back the staged pair.

The 22 records include 21 additions and a preserved challenge. Of the four scripts, 6E7 previously had English. Its challenge is pixel-identical to Goldenrod. The verifier now supports an explicitly marked row that advances automatically at 144 pixels. All nine paired cases passed including 66 screens, 80,059 pixels, four names, weak and strong returns to Gwayne and the actual recruitment flags. Phase 7 should check contrast against Gwayne’s cave and continue through the movement and fight.

One agent. At staging 64,805,358 tokens and 163,516 seconds. This interval took 74,844 goal tokens over 7m 32s. Phase 5 has added 975 records and 430 scripts in 3h 07m 12s of active work, using 1,890,174 tokens. Across 49 builds since Chamomile 7,271,797 tokens covered 12h 24m 52s. Story estimate 35%, overall 67%. The latest three builds slowed to 112 records per hour. Use larger groups of related field dialogues and sample distinct layouts.

Start with tools.jacaranda.read() at 2,430 records and 996 scripts. The narrow list has 38 short entries in 22 scripts. For larger groups, expand matching around contiguous Japanese scenes and speaker variants, including eastern events 0CC–0E7. See work/dragon/candidates.json for initial suggestions. The optional field briefings in AB1–AC8 share 95F, with Godwin’s 85D having separate timing evidence in docs/army-sitrep.md. Keep Zweig separate pending the opponent draw decision.

## 2026-12-26 — Goldenrod, mercenaries and money

[39 comparisons](work/goldenrod/index.html) · [Verification](docs/goldenrod.md) · [35 regression tests](work/goldenrod/tests.log) · [Report tests](work/goldenrod/progress.log) · [Pace](work/cumin/progress.html#pace). The private IPS 4d6144e7 applied to Japanese v1.1 reproduces the staged 8 MiB ROM 59d48fe8. Checked both files again from disk.

Goldenrod adds 31 Steam records to 14 scripts and uses 2,922 bytes in bank 67. The 20 paired Mesen cases include 63 checked English screens and 86,175 text pixels. We verified the offers and both payouts on each side with assisted war outcomes. The bank card, full bag, refusal and transfer branches matched Harebell. The first shop trial stalled clearing a nonexistent window at 88D from 88E. Moving the clear to the question in 88C repaired both paths. Real shop inputs spent 1,600 aurums on the Gothic Axe and triggered the clue. Save natural routes for Phase 7.

One agent. At staging the counters read 64,730,514 tokens and 163,064 seconds. This interval used 143,074 tokens over 12m 26s. Phase 5 adds 954 records in 427 more scripts in 2h 59m 40s of active work and 1,815,330 goal tokens. Across all 48 builds since Chamomile, 7,196,953 tokens covered 12h 17m 20s. Goal tokens per active hour fell 66.4%. The patch interval gives 304 records per hour against 94 before. Removing the 233 choices from Phase 5 and combining the dance fragments still yields 210 per hour. Keep the 34% story and 66.6% overall estimates. Free space 307 GiB.

Continue from tools.goldenrod.read() with 2,409 records in 993 scripts. The 42 short matches in 24 scripts are a subset. Look at Gwayne in 6E7, 6E9 and 6EA and Sarah’s 08F conversation. Preserve the earlier 6E7 translation. Keep Zweig separate pending the opponent draw decision.

## 2026-12-26 — Harebell, the Minstrel’s tales and five more dialogue regions

[44 comparisons](work/harebell/index.html) · [Notes](docs/harebell.md) · [54 regression tests](work/harebell/tests.log) · [3 report tests](work/harebell/progress.log) · [9 reader and allocation tests including reruns](work/harebell/allocation.log) · [Pace](work/cumin/progress.html#pace). The private IPS 2764c066 applied to Japanese v1.1 reproduces the staged 8 MiB ROM b5664111. Verified the files again from disk. Harebell uses Elder as its parent. Zweig remains separate.

All 35 Steam records in 8C1–8CB are in the build. The 15 assisted Mesen pairs include 60 English screens and 126,121 checked pixels. Both choices and the blocked continuation of the dragon tale preserve the quest flags. Testing from 8BD caught the recruitment text appearing on the same row as the live name. The four affected verses now wait and close before recruitment. New and classic menu paths reach the same party flag. Confirm pace in a real pub during Phase 7.

The additional 89,712 bytes of candidate space came from five guarded regions within the existing 8 MiB cartridge. The synthetic and final reader comparisons each exercised 242,696 decisions against Elder. The final selector test checked 3,072 entries. The current nine regions have 97,760 bytes available in separate runs. Each passed a disposable write and readback, including 73 after updating its old reader check. For future work use tools.harebell.read(), cartridge_audit.survey(cart) and field_blocks.edits with the selected bank. Pass a single survey of the same image when grouping multiple banks. No need to reinstall the reader. The largest remaining run is 3,432 bytes in 61. Reserve the trial helpers 7AC, 7AD and 7AF–7B2. The planned Zweig trial will need a rebase and fresh captures before inclusion.

One agent. Staging counters 64,587,440 tokens and 162,318 seconds. The interval from Elder includes the separate tournament trial, progress review and storage work, totaling 304,092 tokens in 26m 43s. Phase 5 has 923 additions in 413 more scripts across 12 builds, using 1,672,256 tokens in 2h 47m 14s. Patch time gives 315 records per hour versus 94 before the pivot, including 110 longer entries versus 39. The 47 builds since Chamomile used 7,053,879 tokens over 12h 04m 54s. Story estimate 34%, weighted total 66.6%. Free space 307 GiB.

Continue with 2,378 records in 979 scripts. The short candidate list has 44 passages in 26 scripts. Look beyond that list by grouping nearby Steam records around each confirmed match. Start with connected quest dialogues such as 08F–091, 02F–035 or 6E9–6EA and check current selectors and partial translations before writing. Keep the existing native waits, control branches and shared substitutions where possible.

## 2026-12-26 — Zweig tournament trial, separate from Elder

[13 pairs](work/duke/index.html) · [Cartridge and replay checks](work/duke/verified.json) · [Tests](work/duke/tests.log). The trial 2b474974 stays out of the accepted count and build folder pending the decision on randomized opponents. Elder remains the parent. Recreate with `python3 -B -m tools.duke_check`. The in-memory IPS reproduced the trial. Keep 7AC, 7AD and 7AF–7B2 clear for this work. The extra events are helpers for 5CC. Only 5CC and 5D0 should be counted as source scripts.

Kept the 5CC entry, eligibility, menu handler, match progression and award commands at their original addresses. The three signup timings used the same unchanged draw code. Both versions reached FB9799 at 29917 and returned to the original menu and event positions. Each produced three different brackets with twelve distinct teams including the player. English at +2 reproduced Elder at +0. The separate Mesen fixture starts after signup and matched the draw, formation and first battle. The Japanese plural helper sets EFF0 but reads the pointer at EF00. Setting F319 by itself did not force the singular invitation. The singular fixture sets the pointer at the comparison on both cartridges. The award fixture starts at FB984D in the opening room. Both changed only the first bag slot to DD 01, paid 10,000 aurums and changed F474, F486 and F4B0 identically. A full tournament playthrough remains for Phase 7.

For the speed comparison at 19:19 Toronto time, the last 888 accepted records in 9,746 elapsed seconds since Starflower give about 328 per hour including unfinished work. The comparable 311 longer records give 115 per hour. Through the last completed build the rates are 357 and 125. The goal counter at this interim check was 64,445,350 tokens and 161,509 seconds. Continue from Elder for independent work. Rebase and rerun the trial if other work lands first.

## 2026-12-26 — Elder, the Professor and the Moses gates

[80 comparisons](work/elder/index.html) · [Notes](docs/elder.md) · [64 tests](work/elder/tests.log) · [Report tests](work/elder/progress.log) · [Pace](work/cumin/progress.html#pace). Applying IPS 01eefce7 to Japanese v1.1 reproduced e3c8e7e1. All 27 assisted Mesen pairs and 97 checked screens passed. The two earlier English lines in 5B8 and 5C5 count once. Both scripts now have complete dialogue. The 111 additions include 63 short fragments of the Professor’s dance. Its original delays and movements remain in order and its final pause is ten frames later. Restored two manual waits before staging. Both Moses entrances reach 663, with all eight heroes checked across the pair. Replay the separate mansion events together during Phase 7.

One agent. Staging counters were 64,283,348 tokens and 160,715 seconds, an increase of 98,243 tokens in 719 seconds. Since the Phase 4 review, 11 builds have added 888 distinct records across 402 additional scripts, using 1,368,164 tokens in 2h 20m 31s. That is 379 per active hour and 649 per million tokens. Patch time gives 357 per hour, or 332 if the 63 dance fragments count as one, versus 94 earlier. The 46 post-pivot builds and reviews used 6,749,787 tokens in 11h 38m 11s. Planning estimate 66.2% with story at 33%. 309 GiB free.

Continue from tools.elder.read() and work/cumin/coverage.json with 2,343 records in 968 scripts. Reserve 7A0–7AB and BF4–BF9. The common writer and checks support bank 4D and timed line cues. Remaining pools have 8,392 bytes in 4D, 768 in 4F, 5,904 in 75 and 1,128 in 73. No single free span exceeds 712 bytes. Check 5CC and 5D0 for the tournament and the remaining 53 short candidates in 30 scripts. The new scroll fixture can help with 8C6–8CA. Continue separate audits of partial events and unmatched text. Plan the next field pool before another large batch. No full expansion bank is unchanged. Inspect existing marker coverage, previous reservations, actual references and mapped regions before allocating more space. Bank 4C after 30C0 and 72 after 44E0 have long stretches matching the original mirror, with ownership still to be checked.

## 2026-12-26 — Mullein, Moses and Deadman’s Well

[Gallery](work/mullein/index.html) · [Notes](docs/mullein.md) · [60 tests](work/mullein/tests.log) · [Report tests](work/mullein/progress.log) · [Pace](work/cumin/progress.html#pace). Applying 5f272b4c to Japanese v1.1 reproduced 56fdc876. The 58 new Steam entries in 22 events occupy 98 stored renderings. The 26 assisted Mesen pairs checked 97 English screens, 116,996 text pixels and 13 choices. Both 2,000 advances and the 5,000 and 6,000 rewards match. The fixture skips local transfers and battles. Check real actors and transitions during the full playthrough. Earlier tests exposed a scrolled duel question, overlapping options and the reversed tense of the rumor. Both tenses and both menus now pass.

One agent. At staging the goal counters showed 64,185,105 tokens over 159,996 seconds. This interval used 165,330 tokens over 945 seconds including the requested pace comparison. The ten Phase 5 builds added 777 records and 393 scripts for 1,269,921 tokens in 2h 08m 32s of active time, or 363 per hour and 612 per million. Patch times give 340 per hour against 94 earlier. Since the pivot, 45 builds and reviews used 6,651,544 tokens in 11h 26m 12s. Estimated overall progress 65.8%, story and quests 32%. Storage had 307 GiB free.

Continue from tools.mullein.read() and work/cumin/coverage.json with 2,232 records in 959 scripts. Reserve 7A0–7A5 and BF4–BF9. Current pools have 5,904 bytes in 75, 1,464 in 4F, 1,128 in 73 and 14,880 in 4D. Extend field_blocks and town_choices_check to the existing 4D reader and marker table. Plan for the next audited storage region as capacity runs low. The separate Moses pass in 663 appears to be Steam 38119 with all eight speakers and leads from 661 and 662. Include it with other protagonist dialogue. Check the 5B0 group and 8C6–8C9 among the 60 short candidates in 32 scripts. Continue auditing partial and unmatched scripts separately.

## 2026-12-26 — Begonia, Robin and the bandit's offers

The [rolling comparison](work/cumin/progress.html#recent) now measures the latest three builds as well as all Phase 5 patches against the same pre-pivot interval. Seafoam through Begonia added 113 records in 31m 57s, or 212 per hour. With at least ten English words per Steam record, the earlier interval averaged 39 per hour, Phase 5 averaged 128 and the last three builds averaged 56. This filter counts all variants within one ID together. It is a check on the contribution of short replies. [Report tests](work/begonia/pace-tests.log).

[Gallery](work/begonia/index.html) · [Notes](docs/begonia.md) · [56 tests](work/begonia/verified-tests.log) · [Report tests](work/begonia/progress.log) · [Progress](work/cumin/progress.html#pace). Japanese v1.1 plus IPS 4183fc6b reproduced ROM f4acb181. The 70 distinct Steam records in 15 scripts include two short exclamations in one text run. All 69 runs passed readback and appeared in 73 checked screens. The 22 assisted pairs covered 20 selections and 86,683 text pixels. The Japanese v1.1 image separately confirmed the bandit's third promise of 3,000 pays 2,745. Leave that discrepancy in the review log. The original game and both builds ended with 2,845 from a starting wallet of 100. The pub fixtures use Yarmouth's local jump table. Natural triggers and actor positions for 634 and 635 need review.

One agent. At staging the goal reached 64,019,775 tokens in 159,051 seconds. This interval used 99,856 tokens over 711 seconds. The nine Phase 5 builds added 719 records and 371 scripts for 1,104,591 tokens in 1h 52m 47s. That is 383 records per active hour and 651 per million tokens. Elapsed patch times give 355 per hour versus 94 in the earlier mixed sample. The 44 post-pivot builds and reviews used 6,486,214 tokens in 11h 10m 27s. Planning estimate 65.4% overall with story at 31%. Storage had 307 GiB free.

Continue from tools.begonia.read() and work/cumin/coverage.json with 2,174 records and 937 scripts. Reserve BF4–BF9. The field allocator now handles bank 75 including split marker writes. Free bytes are 16,008 in 75, 2,320 in 4F, 1,128 in 73 and 14,880 in 4D. The short-window queue has 67 passages across 35 scripts. Investigate the Moses events 63D–63F and 65F, including native party voice and battle branches. Use work/shorts/see.py with begonia as the base and work/shorts/talk.py for nearby Steam records. The queue is partial and many more records need manual grouping.

## 2026-12-26 — Seagrass, Vanguard launches and the Abyss Gates

[Gallery](work/seagrass/index.html) · [Notes](docs/seagrass.md) · [53 tests](work/seagrass/tests.log) · [Report tests](work/seagrass/progress.log) · [Project pace](work/cumin/progress.html#pace). Japanese v1.1 plus IPS a276a160 reproduced the private 8 MiB ROM 2ba2b8ab. This adds 29 Steam entries in 14 scripts. The 26 assisted pairs verified all 41 versions, 86 screens, 64,106 text pixels, 18 choices, both launch exchanges, the animation commands and five distinct battle arguments. Restoring the smaller balloon after the power report centered the launch call. An explicit newline kept the menu below the gate observation. Positioning alone left the enemy captions split across rows, so the script sets their width too.

One agent. At staging the goal counters were 63,919,919 tokens over 158,340 seconds. This interval used 85,668 tokens in 602 seconds. Eight Phase 5 builds added 649 distinct records and 356 scripts over 1h 40m 56s of active work and 1,004,735 goal tokens. Rates were 386 per active hour and 646 per million. Elapsed patch times give 355 per hour versus 94 in the earlier mixed sample. The 43 post-pivot builds and reviews used 6,386,358 tokens over 10h 58m 36s. With both launches and all four gate entrances implemented, the planning estimate is 65% overall with story at 30%. Storage had 308 GiB free.

Continue from tools.seagrass.read() and work/cumin/coverage.json at 2,104 records in 922 scripts. The assisted gate checks end at the battle instruction. Keep the fourth gate, after-battle and late party events separate. The 4F bank has 2,320 usable bytes. Extend the shared field allocator and marker verification to the existing 75 reader for the next group. The short-window queue starts with 634, 5B0, 045, 0D2, 65F, 8C6, A20 and AF8. Check actual controls and partial translations before grouping. Preserve BF5–BF9.

## 2026-12-26 — Seafoam, Vanguard at night and the stolen dolphin

[Comparison](work/seafoam/index.html) · [Checks](docs/seafoam.md) · [50 tests](work/seafoam/tests.log) · [Report tests](work/seafoam/progress.log) · [Speed comparison](work/cumin/progress.html#pace). Japanese v1.1 plus IPS 1f8d6526 reproduces private ROM 4f67aff9. Six scripts contain 15 Steam records. Event 5F4 and question 77735 already counted, so the gain is 14 records and five scripts. All 26 English versions appear in 53 verified screens. The 18 assisted Mesen pairs matched the item consumption, 256 quest bytes, delay operands and manual page counts. Event 5F4 previously displayed a Japanese warning followed by an English question. Both are now English.

One agent. Goal counters at staging reached 63,834,251 tokens and 157,738 seconds. The latest interval used 105,267 tokens in 604 seconds. The seven Phase 5 builds added 620 distinct records in 342 additional scripts in 1h 30m 54s of active work using 919,067 tokens. That gives 409 records per active hour and 675 per million. Elapsed time between patches gives 373 per hour versus 94 in the mixed earlier sample. Excluding 188 choices from the new sample gives 260 per hour. Since the pivot, 42 builds and reviews used 6,300,690 goal tokens in 10h 48m 34s, down 66.6% per active hour. The estimate stays at 64.6% overall with story at 29%. Storage had 308 GiB free.

Continue from tools.seafoam.read() and work/cumin/coverage.json with 2,075 records and 908 scripts. Reserve BF5–BF9. Bank 4F has 5,560 bytes left. Use 5F4 with 97=8 9D=F 9A=0 to reach the successful launch. Check both 46=A and the ordinary branch, including 5FD, 5FE and the 619 animation. Keep the 5FF announcements from this build. Extend shared allocation to the existing 75 reader when needed. Continue checking partial selectors separately from the queue of untranslated scripts.

## 2026-12-26 — Samphire, Vanguard and Harman

[Gallery](work/samphire/index.html) · [Verification](docs/samphire.md) · [47 tests](work/samphire/tests.log) · [3 report checks](work/samphire/progress.log) · [Pace](work/cumin/progress.html#pace). Japanese v1.1 plus IPS 09788c37 reproduces ROM caceb8ec byte for byte. The eight new scripts hold 37 distinct Steam records with 108 English versions. The 34 assisted Mesen pairs verified 201 screens, 284,882 foreground pixels, 32 selections, the offer writes and final wallet. The three balances were 100, 3,100 and 5,100 aurums on both builds. Cleared leftover text at the counteroffer, kept Harman’s request visible and fixed 77177 in place. The older direct capture missed a narrower window after the diagram. Both callers now show the full Mahzoz reply.

One agent. The staging counters read 63,728,984 goal tokens and 157,134 seconds. Since Vervain that is 114,068 tokens over 790 seconds. The first six Phase 5 builds added 606 records and 337 scripts over 1h 20m 50s of active time using 813,800 tokens, or 450 records per active hour and 745 per million. By patch timestamps, 406 per elapsed hour compares with 94 in the earlier mixed sample. Since Chamomile 41 builds and reviews used 6,195,423 tokens in 10h 38m 30s. The planning estimate is 64.6% with story at 29%. Storage had 309 GiB free.

Continue from tools.samphire.read() and work/cumin/coverage.json with 2,061 records and 903 scripts. Reserve BF6–BF8 for the three new speech helpers and BF9 for Vervain. Reuse field_voices for A9 dialogue. Free space at this survey was 1,128 bytes in 73, 8,192 in 4F, 21,224 in 75 and 14,880 in 4D. Extend field_blocks and town_choices_check to the existing 75 bitmap for smaller runs as needed. Check the remaining Vanguard approach and launch, additional A9 dialogue and the partial story selector inventory. Do not count the reflow in 5E3 as new coverage.

## 2026-12-26 — Vervain, fairy village and the eastern campaign

[Gallery](work/vervain/index.html) · [Verification](docs/vervain.md) · [44 tests](work/vervain/tests.log) · [3 report checks](work/vervain/progress.log) · [Pace](work/cumin/progress.html#pace). Japanese v1.1 plus IPS 9e06d333 reproduces the 8 MiB ROM a6ef5132. Cartridge readback covers 103 records, including 30931 and 30970 previously translated in 9FF. Net gain of 101 distinct records and 69 additional scripts. 41 assisted Mesen pairs checked 108 screens, 133,851 pixels, seven menu selections and the resulting quest bytes. The alternate letter scene in A01 needed three small windows. The complete tea animation displays the final word. All six rescued fairy directions and the separate random draw passed.

One agent. Staging counters of 63,614,916 goal tokens over 156,344 seconds give 140,061 tokens in 781 seconds since Lunaria, including its progress update. The first five Phase 5 builds added 569 records and 329 scripts over 1h 07m 40s of active time with 699,732 tokens. Rates were 505 per active hour and 813 per million tokens. Patch intervals give 447 per elapsed hour versus 94 in the mixed pre-pivot sample. Since Chamomile, 40 builds and review used 6,081,355 tokens over 10h 25m 20s. The weighted estimate is 64.2% with story at 28%. Storage had 307 GiB free.

Continue from tools.vervain.read() and work/cumin/coverage.json with 2,024 records in 895 scripts. BF9 holds two speeches of 9F3. Keep that helper occupied and exclude it from new story counts. The preceding 9FF copy in 43 stays untouched. Bank 4F has 15,808 usable bytes. The other pools are unchanged. Investigate the protagonist-specific endings of Japanese sentences in 5DB–5E2 and 679, with the money branches as a regression. Audit existing partial scripts separately from the unassigned queue. In particular A22 has an older selector. The party speeches added here do not close the preceding A20 or the endings.

## 2026-12-26 — Lunaria, companions and trials

[Gallery](work/lunaria/index.html) · [Verification](docs/lunaria.md) · [40 tests](work/lunaria/tests.log) · [3 progress checks](work/lunaria/progress.log) · [Pace](work/cumin/progress.html#pace). Applying IPS b2374428 to Japanese v1.1 reproduced private ROM bb9427c6 byte for byte. All 116 new Steam records across 46 scripts passed readback. The 39 assisted Mesen comparisons include 29 menu selections, 118 English screens and 174,292 foreground pixels. The samples caught a conditional skip into Zhi Ling’s first line and a broken word in 97A. Both branches and the small window passed after reflow. The eastern sample stops at the transfer to 9FF.

One agent. At staging the goal read 63,474,855 tokens over 155,563 seconds. The interval since Feverfew used 160,042 tokens in 974 seconds. The first four Phase 5 builds added 468 records and 260 scripts in 54m 39s of active time using 559,671 tokens. That yields 514 records per active hour and 836 per million. The 63m 18s between patches includes the Phase 4 review. That gives 444 records per elapsed hour versus 94 in the mixed pre-pivot sample. Removing all 170 selectable answers from just the new sample leaves 282 per elapsed hour. Since Chamomile, 39 builds and review used 5,941,294 tokens in 10h 12m 19s. The weighted estimate is 63.8% with story at 27%. Storage had 311 GiB free.

Continue from tools.lunaria.read() and work/cumin/coverage.json with 1,923 records in 826 scripts. The existing bank 4F reader has 29,048 bytes left. Other pools have 2,392 in 73, 21,224 in 75 and 14,880 in 4D. Check the fairy choices in 6A3–6AB including their shared ending and the relative branch. Keep the remaining Vanguard branches, the timed launch and the 9FF continuation on the Phase 5 list.

## 2026-12-26 — Feverfew, voyages and requests

[Comparison](work/feverfew/index.html) · [Notes](docs/feverfew.md) · [36 tests](work/feverfew/tests.log) · [Report checks](work/feverfew/progress.log) · [Pace](work/cumin/progress.html#pace). IPS a493d66b applied to Japanese v1.1 reproduces the 8 MiB ROM 397979a9. All 121 new records in 55 scripts passed readback. The 32 assisted pairs checked 27 menu selections, 256 quest bytes per case and 134,885 foreground pixels across 85 screens. The initial payment answer retained the greeting. Entering the mountain through 6E3 exposed a clipping issue hidden by the direct fixture. Both repairs passed. A short trial stopped recording after the submarine script returned. The final extended run descends twice and surfaces from the last prompt.

One agent. Staging counters were 63,314,813 goal tokens in 154,589 seconds. The interval since Catmint includes its progress report and took 118,890 tokens in 727 seconds. Phase 5 added 352 distinct Steam records across 214 scripts in 38m 25s of active time, or 550 records per active hour and 881 per million tokens. Patch times give 448 per elapsed hour compared with 94 before the pivot. Since Chamomile 38 builds and review used 5,781,252 tokens in 9h 56m 05s. About 63.4% overall with story at 26%. Storage had 312 GiB free.

Continue from tools.feverfew.read(). The ledger has 1,807 records across 780 scripts. The survey finds 2,392 bytes left in 73, 42,896 in 4F, 21,224 in 75 and 14,880 in 4D. Extend the field block allocator with one of the existing readers and its marker checks as needed. Reuse town_choices.read_groups for matched text, including the island and town conversations still outside the nearby queue. Script 767 has the first shared gender-dependent question in this group. The protagonist-specific Vanguard exchanges in 5DB–5E2 and 679, the live hair question in 41D and the timed launch remain. The old Foxglove ferry artifact is reserved. Its active 612 script now comes from Feverfew.

## 2026-12-26 — Catmint, town choices and replies

[Comparison](work/catmint/index.html) · [Verification](docs/catmint.md) · [24 tests](work/catmint/tests.log) · [Report checks](work/catmint/progress.log) · [Speed comparison](work/cumin/progress.html#pace). The Japanese v1.1 IPS 951592b1 reproduces the private 8 MiB image b34529c1. All 145 records across 73 scripts decode as expected, including 67 choices. The 22 paired Mesen cases check 13 menus, 256 quest bytes per case and 66,416 foreground pixels. The three-choice Black Xuan route ends four frames earlier with two background pixels one shade darker. See the verification notes.

At staging the goal counters were 63,195,923 tokens and 153,862 seconds. One agent. The latest interval used 154,878 tokens over 884 seconds. Phase 5 so far added 231 distinct records across 159 scripts for 280,739 tokens over 26m 18s of active time, or 527 per active hour and 823 per million tokens. Using patch times on both sides gives 396 per elapsed hour from Starflower to Catmint including the Phase 4 review, compared with 94 from Jonquil to Chamomile. The new sample is short and includes 67 menu rows. Since the pivot, 37 builds and review took 5,662,362 tokens in 9h 43m 58s, averaging 581,783 per hour. Storage had 313 GiB free. The weighted estimate is 63% with story at 25%.

Continue from tools.catmint.read(). The coverage ledger has 1,686 distinct Steam records across 725 scripts. Bank 73 has 12,144 bytes free. Check available event pools before the next large group. Reuse the town compiler for compatible script runs. Account for the full-party reply in 41D separately and verify any 4E skips crossing text before relocation.

## 2026-12-26 — Bellflower, first Phase 5 conversations

[Search and compare 86 conversations](work/bellflower/index.html) · [Scope](docs/bellflower.md) · [36 tests](work/bellflower/tests.log) · [Three report checks](work/bellflower/progress.log) · [Pace](work/cumin/progress.html#pace). Private 4827dd89 ROM and b0d64a9b IPS round trip on Japanese v1.1. All 118 English pages decode from the image. Eleven assisted Mesen samples match the two quest flag write patterns, two conditional destinations, waits and 33,057 English foreground pixels across 21 pages. The first observer missed scripts ending with a flag command. Both pairs passed with the shared return hook. Natural speaker positions and playthroughs remain in Phase 7.

At staging the goal read 63,041,045 tokens in 152,978 seconds. Including the preceding progress report, 86 distinct records took 125,861 tokens and 694 seconds after the combined review. That is 446 records per active hour and 683 per million tokens in this group. Earlier patch timestamps gave 94 per elapsed hour. Different clocks and an unusually high proportion of short replies limit the comparison. Since Chamomile 36 builds and the review used 5,507,484 tokens in 9h 29m 14s. One agent. About 62% overall. Storage had 313 GiB free.

Continue from tools.bellflower.read(). The ledger in work/cumin/coverage.json holds 1,541 active Steam records across 652 scripts. None of the 86 additions appeared in the 242 nearby-match queue. Match complete glyph runs from event_rebuild.extract(rom,extended=True) against Steam using residents.japanese plus the new readings. Work through shared replies, conditional scenes and the rest of the town events. Check joins into earlier scripts and actual speaker windows. The 73 allocator has 23,568 bytes available, reserves earlier experiments and verifies the reader once per batch. Use residents.pages, field_blocks.Script and the common return at C0:3756 in tests/mesen/residents.lua. The early failed traces for 04D and 0BA are separate from the verified -flags captures.

## 2026-12-26 — Phase 4 complete on Starflower

[Combined comparison](work/phase4/index.html) · [Scope](docs/phase4.md) · [Progress and speed](work/cumin/progress.html#pace). All 67 retained checks and four new combined tests passed. The 12 updates and the Japanese v1.1 IPS both reproduce 088b1262. No new build. The final review raised the Phase 4 estimate from 65% to 100% of the known inventory. Overall weighted effort is now 61.8%, including 22% of story work and 30% of testing and editing. The review added no dialogue.

One agent. At verification the counters were 62,915,184 goal tokens and 152,284 seconds. The review used 117,248 tokens over 521 seconds. Since the Chamomile pause, 35 builds plus review took 5,381,623 tokens in 9h 17m 40s, averaging 579,015 per hour. The earlier goal averaged 1,743,089. Free storage was 313 GiB. Compare future story work to 515 field records over 5h 27m before the pivot. That baseline uses patch timestamps and has no separate token reading.

Phase 5 starts from tools.starflower.read(). The progress command now exports work/cumin/coverage.json with 1,455 Steam IDs in 566 scripts. The initial scan found 242 candidate passages including 48 in partly covered scripts. Use actual SFC boundaries and speaker controls. This queue only covers unique nearby matches. It is not the denominator for story completion. See PLAN.md for held scenes and the pause after Phase 5.

## 2026-12-26 — Starflower, spell tutorials

[Gallery](work/starflower/index.html) · [Verification](docs/starflower.md) · [15 tests](work/starflower/tests.log) · [Pace](work/cumin/progress.html#pace). Private ROM 088b1262 and IPS 84be665b round trip against Japanese v1.1. The 25 Steam records across ten scripts include the early and expanded menus and all four caster diagrams. Eight assisted pairs retain the same granted skills and selection outcomes. The final 69,248 expected foreground pixels match. The first choices move by 2 or 18 frames. An incorrect 13-block automatic wrap split Tempest in the trial. The verified version uses the window dimensions and has a regression test. See the spacing and editing notes for caster positions and Light Wall.

One agent. At staging, 62,797,936 cumulative goal tokens in 151,763 active seconds. This interval used 117,626 tokens in 754 seconds. Since Chamomile 35 builds used 5,264,375 tokens over 9h 08m 59s, averaging 575,359 per hour. Phase 4 is estimated at 65%, giving 58.3% overall. The ledger includes 1,455 records in 566 scripts. Storage had 313 GiB free.

Continue from tools.starflower.read(). Use tools.field_blocks for fixed field rows and aligned bank 73 allocation. Recheck remaining special displays against the SFC. The Fullbright proposal and instructions were covered in Foxglove, the two tank entrances in Meadowsweet. The Matriarch trials and relic list in 8CB have field dialogue. Check the menu and diagram boundary before assigning to Phase 5. Hold the registration trial and dream item timing as planned. The combined Phase 4 cartridge review is outstanding.

## 2026-12-26 — Meadowsweet, training choices and drills

[Comparison](work/meadowsweet/index.html) · [Scope and timing](docs/meadowsweet.md) · [16 tests](work/meadowsweet/tests.log) · [Pace](work/cumin/progress.html#pace). The private ROM 6b0cc9f5 and IPS 66254057 round trip from Japanese v1.1. Mesen checked all four choices, the full four-page Steam guide and three cards. A longer timer changed the first battle picture. With revised waits all calls agree and the first formation matches at 300 frames. The other two calls used a battle skip in Lua. Keep the natural training sequence for Phase 7.

One agent. At staging, 62,680,310 cumulative goal tokens in 151,009 active seconds. This interval including the progress review used 157,025 tokens in 730 seconds. Since Chamomile 34 builds took 8h 56m 25s and 5,146,749 tokens, averaging 575,681 per hour. Phase 4 is estimated at 62%, giving 58% overall. The ledger contains 1,430 records in 556 scripts. Storage had 313 GiB free.

Continue from tools.meadowsweet.read(). The 73 reader check now recognizes the original four Oxalis selectors after verifying the independent prologue layout. Use cartridge_audit.survey for the next allocation. The two tank entrances match Japanese v1.1 on 17 screen samples and both map returns. Check the remaining special screens and tutorials, then the combined Phase 4 cartridge. Keep the registration trial and dream items on hold.

## 2026-12-26 — Snowdrop, 1995 staff roll

[Gallery and directory](work/snowdrop/index.html) · [Notes](docs/snowdrop.md) · [12 tests](work/snowdrop/tests.log) · [Pace](work/cumin/progress.html#pace). ROM f31af84b and IPS a0d24ea5 round trip against Japanese v1.1. All 63 active Japanese rows were matched against the original staff group in Steam. The assisted Mesen runs enter AF1 before the last fade and reach the logo. All 37,786 foreground pixels match. The 18 holds and 17 battle durations agree. Transition lengths vary with the lettering. The final sample comes 12 frames earlier and some effects show different animation phases. Editorial and spacing notes are logged.

One agent. At staging, 62,523,285 cumulative goal tokens in 150,279 active seconds. This interval used 82,725 tokens in 540 seconds. Since Chamomile 33 builds took 8h 44m 15s and 4,989,724 tokens, averaging 571,070 per hour. Phase 4 is estimated at 60%, giving 57.8% overall. The field ledger remains at 1,422 records in 554 scripts. Storage had 313 GiB free.

Continue from tools.snowdrop.read(). Reserve the ranges from tools.world_map.layout and tools.staff_roll.changes in bank 79. The idle demonstration sample returned to 805 without additional visible Japanese. Inventory remaining graphics, tutorials and special game screens. Leave dialogue for Phase 5.

## 2026-12-26 — Edelweiss, world map labels and eastern boundary

[Directory and gallery](work/edelweiss/index.html) · [Notes](docs/edelweiss.md) · [12 tests](work/edelweiss/tests.log) · [Pace](work/cumin/progress.html#pace). ROM 1caa5547 and IPS 221ecc08 round trip against Japanese v1.1. Use this or a later build for Xuan and Huang. The previous Grove graphic at F9:99E8 replaced the FF ending their destination list. The repair shifts that table one byte and preserves all 22 Mesen setup captures. The map uses 52 names at 64 stops. A failed timing trial moved the cursor three pixels too far. The revised label timing matches the clock, inputs, party and event fields across 1,255 travel ticks and 1,764 assisted ticks. All placements and both assisted eastern arrivals passed. Full route validation remains in Phase 7.

One agent. At staging, 62,440,560 cumulative goal tokens in 149,739 active seconds. This interval used 128,317 tokens in 795 seconds. Since Chamomile 32 builds took 8h 35m 15s and 4,906,999 tokens, averaging 571,412 per hour. Phase 4 is estimated at 55%, giving 57.3% overall. The event ledger remains at 1,422 records in 554 scripts. Storage had 313 GiB free.

Continue from tools.edelweiss.read(). Preserve the repaired F9:99E8 sentinel, the shifted star masks and the bank 79 reservations in tools.world_map.layout. Identify the original credits and any unhandled graphics, demonstrations, games and tutorials. Keep field dialogue for Phase 5.

## 2026-12-26 — Hollyhock, the Zweig bracket

[Gallery and team directory](work/hollyhock/index.html) · [Verification](docs/hollyhock.md) · [16 tests](work/hollyhock/tests.log) · [Pace](work/cumin/progress.html#pace). ROM 2d9b24aa and IPS 496e6655 round trip against Japanese v1.1. All 16 teams match the Steam IDs. The saved gate draw agreed for 1,206 samples. Assisted draws reached the first fight on frame 1,667. Checked 212 label appearances, both winner panels and four redraws of the special Tournament formation. See the notes for a walking pose and a hall lighting difference. Registration dialogue remains in Phase 5.

One agent. At staging, 62,312,243 cumulative goal tokens in 148,944 active seconds. This interval used 154,521 in 885 seconds. Since Chamomile 31 builds took 8h 22m and 4,778,682 tokens, averaging 571,157 per hour. The event ledger remains at 1,422 records in 554 scripts. Estimated Phase 4 progress is 50%, giving 56.8% overall. Storage had 313 GiB free.

Next use tools.hollyhock.read(). Reserve both tools.bracket.layout and tools.prologue.layout and the three formation ranges in docs/hollyhock.md. Check original map labels, credits and remaining graphics, tutorials and games. Keep field event dialogue in Phase 5.

## 2026-12-26 — Oxalis, the automatic prologue

[Four paired panels and two controls](work/oxalis/index.html) · [Notes and remaining inventory](docs/oxalis.md) · [12 tests](work/oxalis/tests.log) · [Pace](work/cumin/progress.html#pace). ROM 883fbc98 and IPS 87696340 round trip against Japanese v1.1. Steam event lines 15685, 15707, 15731 and 15756 are on the cartridge. The separate renderer at FF:39E9 uses the original map and tile transfer code. All four maps, their tiles and 28,101 white pixels passed. Two panels start one or two frames earlier. Both replays reach 809 on frame 6,827. The same Start input skips to the same title image. See the polish log for contrast and pace.

One agent. At staging, 62,157,722 cumulative tokens in 148,059 active seconds. This interval used 107,160 tokens in 655 seconds. Since Chamomile 30 builds took 8h 07m 15s and 4,624,161 tokens, averaging 569,420 per hour. The event ledger includes 1,422 records in 554 scripts, four of each from the automatic panels. Phase 4 is estimated at 45%, giving 56.3% overall. Free space was 313 GiB.

Continue Phase 4 from tools.oxalis.read(). Reserve bank 59 allocations in tools.prologue.layout and the four event slots 805–808. For the Zweig tournament trace C5:CA21, C5:CA65 and the bracket caller. It reads 12 IDs at 0700 and the 16 names at FD:5960. The Steam tournamentTable commands begin at event source line 82492. Use an assisted opening event or a menu fixture. Keep field event dialogue for Phase 5. Other leads are in docs/oxalis.md.

## 2026-12-26 — Mimosa, company setup and defense

[Gallery and searchable directory](work/mimosa/index.html) · [Notes](docs/mimosa.md) · [37 tests](work/mimosa/tests.log) · [Pace](work/cumin/progress.html#pace). Private ROM f8623636 and IPS cfa289a9 round trip against Japanese v1.1. Setup and takeover use the existing business painter. A pixel comparison caught clipped capitals and a descender in the defense panel. The revised header, trading town and description pass. The paired runs match on 80 state samples across five routes, including the assisted purchase and takeover. The audit checked 108 labels and both auction templates. All 536 business slots are classified, including 19 provisional numbered labels. Natural occurrences, editing and full playthroughs remain for Phase 7.

One agent. The combined tests initially reached Python’s import recursion limit. The verified Polyanthus reader now loads independently of the Phase 3 builders. The focused suite includes the prior tournament checks. At staging, 62,050,562 cumulative tokens in 147,404 active seconds. This interval used 163,268 tokens in 888 seconds. Since Chamomile 29 builds took 7h 56m 20s and 4,517,001 tokens, averaging 568,971 per hour. Free space was 313 GiB. Phase 4 is estimated at 40%, giving 55.8% overall. Field coverage remains at 1,418 records in 550 scripts.

Next use tools.mimosa.read() and reserve the areas in tools.trade_setup.layout and changes, including 6C:98A0 and the redirect at 6C:1BE6. Inventory remaining minigames, graphics, tutorials and credits in Phase 4. Keep field events in Phase 5.

## 2026-12-26 — Wisteria, quarterly results and news

[Gallery and inventory](work/wisteria/index.html) · [Notes](docs/wisteria.md) · [22 tests](work/wisteria/tests.log) · [Pace](work/cumin/progress.html#pace). ROM 5bd958bb and IPS 8dcee24f round trip against Japanese v1.1. The pair includes 46 new slots plus the corrected group call and acquisition heading. The acquisition uses the Asphodel property table with the double-width painter. Both group prompts now match their Japanese counterparts. The longest news messages break before Pidona or Dophore. The full news table, partner changes, acquisition, skill and quarter labels passed the image checks. See the fixtures for the two win flags, partner list and sale display substitutions. At tick 2460 the coin transfer advanced one step. Both replays matched their parent on settled contributions and quarterly outcomes. The first closes at 439,942 and rank 38, the second at 541,830 and rank 39.

One agent. At staging, 61,887,294 cumulative tokens in 146,516 active seconds. This interval used 107,011 tokens in 711 seconds. Since Chamomile 28 builds took 7h 41m 32s and 4,353,733 tokens, averaging 565,992 per hour. Phase 4 is estimated at 35%, moving the overall estimate to 55.3%. Field coverage remains at 1,418 records in 550 scripts. Free storage was 313 GiB.

Next use tools.wisteria.read() and tools.trade_results_check.inventory(cart). Of 536 business message slots, 482 have English handling, 18 are empty and 36 need review. Reserve all ranges in tools.trade_results.layout and asm/trade_results.asm. For setup inspect C4:BC8B and BD88, including the native hero, suffix and highlight redraw on B. The takeover warning starts at C4:ADE1 with the business and particles 61 and 51, then 354. Use Steam system 1051. Check AE6B and the other rank callers. The six unit entries include superseded code after C4:3C9A, but message 0 is still drawn as a currency mark. Check active callers before classifying. Use the source table and fixtures to distinguish placeholder labels from missing gameplay translations. Remain in Phase 4.

## 2026-12-26 — Asphodel, negotiation messages and eastern properties

[Gallery and inventory](work/asphodel/index.html) · [Notes](docs/asphodel.md) · [23 focused tests](work/asphodel/tests.log) · [Pace](work/cumin/progress.html#pace). Verified 8 MiB ROM f69dac07 and IPS 95cfa63a. The original export missed 52 slots after company 202. Four of those extra names appear in the parent lookup. Reserve the new table at 6C:5820 and all ranges in tools.trade_actions.layout. Keep both 4C32 bounds in the reader. The second one corrects the outer rows. Mesen checked 255 names, six blanks and all 68 sentence patterns. Two Pidona replays matched all 25 samples for selection, balances, prices and bids. Smile changes scratch at 0A01 during three samples. Compare the stable reply at 2420, since tick 2400 can still show Julian’s announcement. Review drafts in docs/editorial.md.

At staging, one agent used 61,780,283 cumulative goal tokens over 145,805 active seconds. The interval used 146,382 tokens in 815 seconds. Since Chamomile 27 builds took 7h 29m 41s and 4,246,722 tokens. The rate is 566,628 per active hour, 67.5% below the old rate. This measures resource efficiency. Story throughput awaits Phase 5. The estimate stays at 54.8% overall, with 1,418 distinct field records in 550 scripts.

Next use tools.asphodel.read() and filter tools.trade_actions_check.inventory(cart) for Review. Of 536 message slots, 436 have English handling, 18 are empty and 82 await review. Check the second group call, partner request, acquisition, sale and learned skill notices against system 1332–1343. Look at C4:48F0 and the existing C4:3C25 prefix. Preserve the rival bid handler C4:4C09. Keep Phase 4 active.

## 2026-12-26 — Calathea, business information and funding

[Gallery and directory](work/calathea/index.html) · [Notes](docs/calathea.md) · [17 tests](work/calathea/tests.log) · [Pace](work/cumin/progress.html#pace). Verified ROM 0991d225 and IPS 9fe705e0 against Japanese v1.1. Added 253 English pointers plus the partner question with a live name. In the 536-slot directory, 398 have an English path, 18 are empty and 120 still need review. This includes tentative or context-specific translations. Eight paired routes cover 77 samples. The limits run covers four additional labels. In total 125 labels matched the font. Group funding reaches 601,056 and own funds 40,800. At tick 2460 each is one increment ahead. All other sampled bid values match. Both earlier requests and all 203 grid names still pass. Use the learned flags from tests/mesen/trade_panels.lua when adding negotiation fixtures. The game rebuilds the list after entering the menu. Never set just its count.

Next start with tools.calathea.read(). Filter tools.trade_panels_check.inventory(cart) for source starting with Review. Focus on the remaining negotiation script. C4:4B72 selects the actor and effect routines, C4:4CA2 uses 125 + DP 4F and C4:4CAF uses 85 + DP 4E. Check the remaster trade_events and system groups against SFC sentence order and subject changes. Retain Calathea's specific meeting particle fix until all the actor sequences are covered. Reuse both new funding controls. Reserve all Calathea bank 6C ranges in tools.trade_panels.changes. Keep the phase active.

One agent. The counters at staging were 61,633,901 tokens and 144,990 seconds, up 330,874 in 1,203 seconds. Since Chamomile, 26 builds used 4,100,340 tokens in 7h 16m 06s or 564,138 tokens per active hour. The combined business work raises the Phase 4 effort estimate to 30% and the overall estimate to 54.8%. The field ledger stays at 1,418 in 550 scripts. There were 313 GiB free.

## 2026-12-26 — Impatiens, business amounts

[Business comparison](work/impatiens/index.html) · [Notes](docs/impatiens.md) · [11 tests](work/impatiens/tests.log) · [Efficiency by phase](work/cumin/progress.html#pace). Verified cartridge 7251ab2c and IPS 0fe1cd2c against Japanese v1.1. Amounts follow the original rounding and both live bid strips show 14 digits. The first trial advanced the rival bid to 151,516. Matching the per-digit rendering cost keeps the bid at 141,688, the estimate at 86,000 and both contributions at 83,076 and 92,532. The separate Day 99 and maximum bid fixture tests display only.

At staging, 61,303,027 goal tokens and 143,787 active seconds. The interval used 152,112 tokens in 827 seconds. Since the pivot 25 builds used 3,769,466 tokens in 6h 56m 03s, averaging 543,608 per active hour against 1,743,089 earlier. The 17 builds following Gladiolus averaged 531,821. One agent. Available storage was 313 GiB. Keep the weighted estimate at 54% until the next inventory review. Field coverage remains 1,418 distinct records in 550 scripts.

Next use tools.impatiens.read(). Reserve the new bank 6C ranges in tools.trade_money.changes. Group the remaining business prompts and commands by the 536-row directory. Include the six extra pointers in tools.trade_money.LABELS when reconciling it. Use the Pidona fixture for the remaining funding options and information screens. Check the Provide Funds dispatch at C4:5B87, rival notices and wider amounts on the narrower panels.

## 2026-12-26 — Ageratum, first business build

[Inventory and gallery](work/ageratum/index.html) · [Notes](docs/ageratum.md) · [25 tests](work/ageratum/tests.log) · [Pace](work/cumin/progress.html#pace). ROM d72129a4 and IPS b3c3c415 verified against Japanese v1.1. Polyanthus remains the Phase 3 control. The shared reader now covers 203 company slots, 26 trading towns and 120 business messages. The first menus advanced the rival bid early. Restoring the command and title drawing time preserves both contributions, 83,076 and 92,532. The full grid found clipped edge rows and cursor overlap. All 203 and four blanks now pass. Keep the 6C allocations in tools.trade_firms.layout reserved. Preserve the shifted first and third rows only where the acquisition masks apply.

Next start from tools.ageratum.read(). Study C4:3C34–3E41 for money. Inspect m0–3, m69, m313–314 and how the maximum values fit with their labels. The shared board forecast occupies one extra tile at 7E:62D6. Reuse the two traces and run normal and wide on each new candidate. Compare fees, values, funds, capital and actual contributions, including Hans Trading, while accounting for the direct-page scratch at 0A00. Keep the bad timing example under work/trade-firms/bd7ecc40. Use the 536-row inventory to group other outstanding labels by screen.

At staging, 61,150,915 goal tokens and 142,960 active seconds. This interval used 185,627 tokens and 1,156 seconds. The 24 builds since the pivot used 3,617,354 tokens in 6h 42m 16s. The field total stays at 1,418 records in 550 scripts. One agent. Available storage was 314 GiB.

## 2026-12-26 — Polyanthus, Phase 3 playtest

[Results and inventory](work/polyanthus/index.html) · [Notes](docs/polyanthus.md) · [115 retained tests](work/polyanthus/retained.log) · [23 additional tests](work/polyanthus/tests.log) · [Progress](work/cumin/progress.html#pace). Verified ROM f02e8f07 and IPS c794c698 against Japanese v1.1. The 70-slot review found two missing Zweig results. Mesen passed 18 assisted cases, including seven one-tick display shifts, and the ordinary Defend comparison. Keep 60:A820–AD5F reserved. Phase 3 implementation is complete. Full campaigns remain for Phase 7.

At staging the goal read 60,965,288 tokens and 141,804 seconds. The interval used 150,470 tokens and 721 seconds. Since Chamomile, 23 builds used 3,431,727 tokens in 6h 23m. Tokens per active hour fell from 1,743,089 to 537,607. The weighted estimate moved from 44% to 54%. The 1,418 field records in 550 scripts did not change. There were 313 GiB available at staging.

Next start Phase 4 from tools.polyanthus.read(). Reuse [Cherimoya](docs/cherimoya.md) and [Pidona Fisheries](docs/business.md) for the business inventory and checkpoint. Keep a single agent and group related screens. No hardware request until a later milestone.

## 2026-12-26 — Forsythia, Battle Prep

[Comparison](work/forsythia/index.html) · [Notes](docs/forsythia.md) · [18 tests](work/forsythia/tests.log) · [Pace](work/cumin/progress.html#pace). Cartridge 0ac3981b and patch 13cc31d1 passed the v1.1 round trip. The high-resolution screen uses C5:B264–C074 and FD:B000. We checked 60 help entries and 89 images. Of 7,200 samples, only the preset stat refresh differed at tick 90. F01E–F020 agree again at 91. The ordinary and swap paths match. Keep the 4E gaps from tactics.changes reserved. Earlier tests caught a stale second graphics plane, the page label and a cursor overlap. Use B button ID 0 in core_boot. Its B constant is a ctypes type.

Next finish the battle and army inventory against this build. Check the FD:9800 directory, including 26–27, the formation count in 30, message particles, victory money and the separate graphic paths. Check relevant earlier readers before closing Phase 3. Use tools.forsythia.read().

Goal at staging was 60,814,818 tokens and 141,083 active seconds. This interval used 158,523 tokens and 951 seconds. The 22 builds since the pivot used 3,281,257 tokens in 6h 10m 59s. One agent. The field ledger is unchanged.

## 2026-12-26 — Heliotrope, all 153 army messages

[Gallery](work/heliotrope/index.html) · [Notes](docs/heliotrope.md) · [24 tests](work/heliotrope/tests.log) · [Pace](work/cumin/progress.html#pace). Heliotrope 1f898009 and IPS 828b712d passed the Japanese v1.1 round trip. The last four reports matched 6,999 samples and 69 pictures. The 38,961 earlier samples and 607 pictures agree with Caladium. The first trial overwrote masks used by earlier reports. The final build checks the 0100–012F gap and handles both FD14 and leaderless on the right side. Keep the negative controls and the edited names. Report 3 is partway through “Casualties” by frame 100. Review singular wording in 42 during editing.

Next check tactics and remaining battle text against the implemented inventory before closing Phase 3. Keep the value check for 36. Start from tools.heliotrope.read and use tools.army_totals.compiled on its parent if extending the army pool. Defer full campaigns.

Staging counters were 60,656,295 tokens and 140,132 seconds. This interval used 156,853 tokens and 1,416 seconds. Since the pivot, 21 builds used 3,122,734 tokens in 5h 55m 08s. Goal tokens per hour fell from 1,743,089 to 527,588. One agent. Compare like-for-like field records in Phase 5. The ledger stays at 1,418 records in 550 scripts.

## 2026-12-26 — Caladium, commander losses and surprise strategy

[Gallery](work/caladium/index.html) · [Notes](docs/caladium.md) · [21 tests](work/caladium/tests.log) · [Pace](work/cumin/progress.html#pace). Caladium 10aa648e and IPS 00b79285 passed the v1.1 round trip. Messages 0, 1 and 22 passed 12,022 samples and 115 picture checks. The earlier 42,000 samples and 737 pictures agree. Keep the matchup negative controls for the 40 non-army actors. The first test of order 22 wrote 6CE5 on the wrong side. The working test sets 6CE1 and checks all six source addresses for each slot. The expected 49 slots include reserved 00 and 47.

The directory has 149 of 153 complete. [Survey](work/army-reports/6b59654c/scan/run.log) covers the remaining four. Reports 2 and 3 share a heading and survivors line. C265, C277, C298 and C2A6 call the two-digit printer at C3:1735. These counts are in hundreds. Entry 42 uses three digits at C69F and C6C4. In 9, C30F and C313 insert the two commanders in eight cells each. C31B and C329 print counts. Compare the matchup routine in tools/army_match.py and keep the leaderless label. The remaining pool has 2,556 bytes in bank 54, 2,603 descriptor bytes and 11,882 data bytes in bank 58. Preserve the parent guards and allocate from the gaps in army_reports.compiled. Finish tactics and battle inventory after the directory.

At staging the counters read 60,499,442 tokens and 138,716 active seconds. The three reports cost 68,681 tokens and 553 seconds. Twenty builds since the change used 2,965,881 tokens in 5h 31m 32s. One agent. The field ledger remains 1,418 records across 550 scripts.

## 2026-12-26 — Lobularia, the gate and the challenge

[Gallery](work/lobularia/index.html) · [Notes](docs/lobularia.md) · [18 tests](work/lobularia/tests.log) · [Pace](work/cumin/progress.html#pace). Lobularia 6b59654c and IPS 0f1e9f52 passed the v1.1 round trip. Entries 19, 76 and 191 complete the commander scenes. The 99 captures cover all eight Steam titles and 48 opponent slots. Of 8,398 recorded samples, 91 move the name column two tiles in 19. The other fields match Japanese. All 35,920 earlier samples and 560 pictures match Amaryllis.

The title reader at C3:0E34 uses 7E:FAF8 through FAFE and FD:B080. Keep the 191 title and command tiles above the live name and formation tiles. The 0f94e193 trial lost the start of Resourceful and overwrote Vee Shield. For more wide transfers use the remaining gaps returned by army_castle.compiled and check space before reserving. The seven reports left in the directory are 0–3, 9, 22 and 42. Survey the live quantities, names and surprise strategy. Check tactics and the remaining battle inventory afterward.

Staging counters were 60,430,761 goal tokens and 138,163 active seconds. The three scenes cost 98,645 tokens and 848 seconds. Since the change 19 builds used 2,897,200 tokens in 5h 22m 19s. One agent. The field ledger stays at 1,418 records in 550 scripts.

## 2026-12-26 — Amaryllis, four commander reports

[Gallery](work/amaryllis/index.html) · [Verification](docs/amaryllis.md) · [15 tests](work/amaryllis/tests.log) · [Speed](work/cumin/progress.html#pace). Amaryllis 1a998649 and IPS db558cd2 passed the Japanese v1.1 round trip. All 5,025 new samples and 60 images passed. Earlier checks cover 30,905 samples and 493 pictures. The 28 changes at 0409 during default names are the expected source bank. The first trial shifted the random cursor. The default lookup now uses a 70-clock wait and the custom continuation uses 948. Keep the scratch clear and the parent guard.

The directory has 143 of 153 messages. The next commander scenes are 19, 76 and 191. In 19 check the native column after Commander. In 76 use the enemy name. In 191 keep both live inserts and verify the ellipsis. Then finish 0–3, 9, 22 and 42, tactics and the battle inventory.

At staging the counters read 60,332,116 tokens and 137,315 active seconds. Since Lantana the four messages and speed review took 91,135 tokens over 614 seconds. Since the pivot 18 builds used 2,798,555 tokens over 5h 08m 11s, 69% fewer tokens per active hour than before. One agent. The field ledger stays at 1,418 records in 550 scripts until Phase 5.

## 2026-12-26 — Lantana, siege and diversion messages

[Comparison](work/lantana/index.html) · [Implementation](docs/lantana.md) · [28 tests](work/lantana/tests.log) · [Speed](work/cumin/progress.html#pace). Lantana 3e6dcc73 and IPS 227853f3 passed the v1.1 round trip. All 12,685 samples agree with Japanese v1.1. The 88 new frames cover every hero name length and the earlier crashes. All 21,025 prior samples and 445 screenshots agree. Entry 116 initially showed Japanese because 7F:C95B was CEB6 and the code checked CEBE. All six use the actual saved pointer. The new commander table at the long operand 66:2AB4 is now indexed by twice the low byte. Use the new dispatch for future entries.

At staging the counters read 60,240,981 tokens and 136,701 seconds. The six additions cost 76,618 tokens and 801 active seconds including the survey. After the workflow change 17 builds have used 2,707,420 tokens over 4h 57m 57s. One agent. The field ledger remains 1,418 records in 550 scripts.

The [Myrtle survey](work/army-captains/ade7d075/scan/run.log) shows the remaining 3C parent words as C393 for 15, C417 for 19, C7FF and C81F for 52 and 53, CA4E for enemy 76, CE77 for 114 and D49A for 191. The 46 in 191 uses FD:B817 for this encounter and 2B saves D4A0. First attach the possessive and unit label in 15, 52 and 53 and the shorter possessive in 114. The old 43 compositor in tools/oregano_menu_phase.py demonstrates the suffix method in 14-pixel cells. Keep the scratch fix in Myrtle. Reuse the pool in tools/army_banner.py, including the eight-way phase for the cells after a variable name. Preserve Lantana and compare to Japanese as well as Lantana. The directory has seven commander messages and seven other reports left.

## 2026-12-26 — Myrtle, six strategy awards and matchup crash repair

[Gallery](work/myrtle/index.html) · [Technical notes](docs/myrtle.md) · [36 tests](work/myrtle/tests.log) · [Pace](work/cumin/progress.html#pace). Use Myrtle ade7d075 and IPS 9360d056. The custom-name compositor stored a multiple of 28 in 0409. In Scilla, Iiiii and WHIJKLA yielded 7C in that byte and entered the wide DMA queue. The fix clears the scratch word before outlining. All 74 matchups now agree with Arnica. Keep that fixture for changes to 7EF3 or the queue. The failed captures in work/army-match/641dbd7b/matrix are useful evidence and have no successful manifest.

The earlier 43 continuation handled Khalid and edited names. The new path uses the native script for 43–48 and the live name reader for all eight heroes. Learned formations use the order clock. The final 13,120 samples agree with Japanese v1.1 outside brief text column shifts. The 26,574 earlier samples include the 44-case award fixture. In the legacy comparison the CPU and random cursor match again by the button pause. The staged pair round-tripped successfully.

At staging the counters read 60,164,363 tokens and 135,900 active seconds. Since Scilla the six messages and crash repair cost 99,764 tokens over 822 seconds. Sixteen builds since the pivot used 2,630,802 tokens in 4h 44m 36s. Field totals remain 1,418 records across 550 scripts. One agent.

Next cover the 13 messages with 3C. The shared name table at 56:736E is indexed by the low byte and verifies the full parent. Check for collisions before extending it. Inspect 79 and 188 together and 15, 19, 51–53, 114–116 and 122 as banners. Treat 76's enemy and the 46 in 191 separately. Then cover 0–3, 9, 22 and 42. Preserve the earlier awards and original campaign logic. Army messages stand at 133 of 153.

## 2026-12-26 — Scilla, live formation and order calls

[Comparison](work/scilla/index.html) · [Verification](docs/scilla.md) · [Tests](work/scilla/checks.log) · [Speed comparison](work/cumin/progress.html#pace). The 641dbd7b ROM and de3764b1 IPS passed the Japanese v1.1 round trip. Entries 6, 7, 67, 192 and 237 cover 171 live combinations plus eight test names. All 5,983 samples and 21,283 earlier samples match. The first trial shifted the clock and addressed formation art incorrectly. In the corrected code X for formations is relative to FD5600, while order X is twice the low cursor word. The gate also checks C95B to keep the menu and awards intact. Preserve the reviewed areas in banks 51 and 56.

At staging the goal counters were 60,064,599 tokens and 135,078 active seconds. Scilla used 365,496 tokens and 1,130 seconds including the baseline, trials and report work. Since the pivot one agent staged 15 builds in 4h 30m 54s with 2,531,038 tokens. The average is 560,584 tokens per active hour, down 68% from 1,743,089 before. Most recent field totals are still 1,418 records and 550 scripts. Use those as the Phase 5 baseline.

Next group the six strategy awards in 43–48. Check the current selector for 38, the two forms of the first page and all available awards in the retained encounter. Reuse the live commander support in 43. The special call in 191 needs its own 46 and 3C values. The directory has 25 open substitutions plus the partial 43.

## 2026-12-26 — Live formation and order baseline on Bergenia

[Assisted fixture](tools/army_live.py) · [Vee Shield](work/army-live/74dc2bce/start/6-1.png) · [Command Retreat](work/army-live/74dc2bce/names/17162-0.png) · [Monster Horde](work/army-live/74dc2bce/names/60699-0.png). The 171 cases and 5,265 samples reach all six draws of each requested slot. In 6 the selector is 7F:7C69. In 7 and 237 it is 7F:6F14. These use zero-based slots at FD:5740. In 67 and 192, 7F:6CE5 and 7F:6CE1 index FD:52C0. The untouched fixture has an empty order in 192, so use the names matrix to check actual labels.

All five calls have 03ED clear. The previous order menu code requires 03ED set. The first formation name is already English, but the suffix is still Japanese. The saved parent script pointer at 7F:C95B is C2D1, C2E6, C935, D4B4 or D7F9 respectively. Assemble each full name and punctuation together across the six live and two or three trailing draws. Retain 192’s Steam line break for Counter. Check 191 separately since the first part needs the commander and the live 46 substitution.

## 2026-12-26 — Bergenia, timed army messages complete

[Playback](work/bergenia/index.html) · [Technical notes](docs/bergenia.md) · [33 checks](work/bergenia/combined.log) · [Report test](work/bergenia/report.log). The 74dc2bce ROM and e2eb070b IPS pass the Japanese v1.1 round trip. Sixteen timed entries cover 440 text draws. All 9,135 new and 36,260 earlier samples match. The first trial finished a word before the final sound. Bergenia reveals whole letters at the original cues. Five four-column draws in 62 and 180 reuse the preceding transfer to prepare a tile. The transfer test reconstructs every tile in these pages from the installed descriptors. Bank 65 now stores even descriptor offsets, indexed by twice the complemented pointer. The higher addresses from 800E hold 22-byte descriptors for prefetch pairs. Keep the report player silent and use its recorded frame intervals. The playback logic passed a simulated walk through 105 capture pairs.

Next cover 30 messages with substitutions and the partial attack award. The FD directory groups naturally by control. The existing 2B formation reader is used by 6, 7, 191 and 237. Orders use 2C in 67 and 192. Six award scripts in 43–48 use 38. Script 22 uses 42. The other live values and captains use 27–2A, 39, 31, 3C, 43 and 44. Reuse existing masks for formations, commands and captains where applicable. Validate actual control operands and both sides. Do not apply the Radom timing survey to the later award selector without checking its own caller.

[Speed through Bergenia](work/cumin/progress.html#pace). One agent. At staging the counters were 59,699,103 goal tokens and 133,948 seconds. The timed message effort since Cowslip used 95,150 tokens and 945 seconds including the baseline survey. Since the pause 14 builds used 2,165,542 tokens over 15,124 active seconds. The rate is 515,469 per hour. Field totals remain unchanged.

## 2026-12-26 — Timed message baseline on Cowslip

[Survey](tools/army_beats.py) · [Number in 36](work/army-beats/301c0a69/survey/36-1.png). The 6,082 samples contain all 440 draws in 16 timed entries, plus the two blank positions in 36. Controls 3B and 2D take eight and sixteen frames respectively. The latter scrolls the window. Use 48-frame A intervals for the three manual waits in the fixture only. Control 41 in message 36 selects a live counter, adds one and calls the existing number printer. The saved state shows 1, with the numeric cursor at 7F:009B. No translation needed there.

For the next build start with the shared report heading and counts in 181 through 186. Split display lines on 24 and 2D, including the 3B cues as part of a line. Derive the short transfer flag from the actual cell index on that line. Reuse bank 71 masks when the original lengths fit. For expanded entries bank 65 below 5000 is getting tight. The 16-byte records can share identical transfers. Preserve the Cleome and Cowslip builds and capture keys when extending the tables.

## 2026-12-26 — Cowslip, fixed army messages complete

[Comparison](work/cowslip/index.html) · [Implementation](docs/cowslip.md) · [28 checks](work/cowslip/combined.log) · [Progress check](work/cowslip/report.log). Cowslip ROM 301c0a69 and IPS bdd100de pass the Japanese v1.1 round trip. All 103 fixed messages have English. The 41 additions include eight with new wrapping or spare columns and 33 with pre-rendered two-bitplane tiles. The six DMA transfers retain the original number of bytes. A timing trial at 20,544 clocks changed a random sample. 20,538 matches across 36,260 samples in the combined fixtures. This includes the 15,168-sample survey, earlier notices, the formation selector, matchup and awards. The window covers the top outline scanline at y=23. White lettering remains intact.

The next group has 16 speech or wait entries. Controls 3B, 37 and 2D appear inside the Japanese runs. Do not convert those to remaster control counts. Compare to the Cowslip recording and reuse the current cursor table. Check the blank operands and displayed value of 36. The 30 substitution entries and attack award 43 remain in addition to this group. Phase 3 is still open.

[Speed](work/cumin/progress.html#pace). One agent. At staging the counters were 59,603,953 goal tokens and 133,003 seconds, up 127,149 and 1,312 from Cleome. Thirteen builds after Chamomile used 2,070,392 tokens in 14,179 active seconds, or 525,666 per hour. Field totals remain 1,418 records and 550 scripts. Keep the 52% overall planning estimate until the remaining battle inventory is reviewed.

## 2026-12-26 — Reflow trial after Cleome

[Trial](tools/army_reflow.py) · [Checks](tests/test_army_reflow.py) · [Goblin Kingdom](work/army-notices/31a023be/wrapped/221-2.png). Eight more fixed messages fit by moving line breaks within uninterrupted text or using spare pixels in a final tile. All 19 rows and 411 samples pass in 31a023be. Trial 78cbf1be lost nine pixels from the end of [82](work/army-notices/78cbf1be/reflow/82-1.png) because the eighth cell lands on a tile boundary. Keep 82 for a larger window or more drawing cells alongside the remaining 32. These eight messages await integration in the next larger build. Cleome remains unchanged.

## 2026-12-26 — Cleome, army notices and workflow update

[Comparison](work/cleome/index.html) · [Notes](docs/cleome.md) · [21 checks](work/cleome/combined.log) · [Progress test](work/cleome/report.log). The 19eede1e ROM and 31948406 IPS pass the Japanese v1.1 round trip. 62 fixed messages add 54 distinct texts and 87 lines. Twelve drafts use SFC wording. The 40 operand on a pause displaced twelve rows in an early trial. Command-aware placement fixed the error. The final image passed 17,619 notice samples and 15,448 inherited samples. Continue with the 41 fixed entries still open. Reflow words within each group of lines where the cell counts allow. Preserve the boundaries of waits and clears. Keep the 30 substitutions, 16 speech entries, incomplete award 43 and control-only value 36 on the list.

[Speed through Cleome](work/cumin/progress.html#pace). At staging the goal counters read 59,476,804 tokens and 131,691 seconds. The directory and notice work since Arnica used 131,360 tokens in 930 seconds. Since the workflow change 12 builds took 1,943,243 tokens in 12,867 active seconds. The rate of 543,691 per hour is 69% below the earlier 1,743,089. The overall planning estimate remains 52%, up from 44% before the change. Field coverage stays at 1,418 records and 550 scripts until Phase 5. The single-agent workflow continues.

## 2026-12-26 — Army text directory after Arnica

[Search all 255](work/army-text/index.html) · [Compiler inputs](tools/army_text.py) · [Nine checks](work/army-text/checks.log). All FD:C000 boundaries and terminators pass against Arnica. There are 153 text entries, 87 numbered placeholders and 15 control-only entries. Control 41 in message 36 produces a value. Only three text entries are complete and attack award 43 is partial. All 25 missing or partial Steam translations have English drafts for later review. The 43 rows with differences in Japanese control streams must keep SFC behavior. None of these new drafts shipped in Arnica.

Next group the 62 fixed messages that fit without additional cells at a 14-pixel stride. Confirm the actual stride and position in each panel type. The two message readers are C3:1CD7 and C3:1D18. Extend the shared Arnica dispatcher while preserving its timing budget. The retained matchup fixture selects a message via 7F:7C65 immediately before C3:1E5B. Use isolated test inputs and check complete output against the English masks. Leave assisted setup outside all staged patches.

## 2026-12-26 — Arnica, Phase 3 army matchup

[Gallery](work/arnica/index.html) · [Checks](docs/arnica.md) · [18 tests](work/arnica/combined.log). ROM b2b33265 and IPS b8a34852 pass the Japanese v1.1 round trip. Battle 235 now displays both commanders and the English soldier totals. Thirty enemy setups point to 29 distinct names. The first timing experiment changed troop movement. The final 8,907 matchup samples and 13,461 previous selector and victory samples pass. The matrix also checks slots outside the army roster stay unchanged. Importing the accumulated battle builders exceeded Python’s recursion limit under unittest. Camellia now imports its compiler only on review or publication. Field totals are unchanged.

One agent. At staging the counters were 59,345,444 tokens and 130,761 seconds, up 162,524 and 1,402 since Gazania. Continue with the army message directory at FD:C000. Keep earlier strategy awards and the native formation, captain and amount substitutions in the shared renderer.

## 2026-12-26 — Gazania, Phase 3 army formations

[Gallery](work/gazania/index.html) · [Verification](docs/gazania.md) · [Pace](work/cumin/progress.html#pace). The d42ee6f1 ROM and 44a97b9b IPS reproduce the same image. All 27 named formation slots match Steam. The first trial changed the timing of some rows. Restoring the original two drawing costs matched all 14,520 samples. Nine focused tests passed before staging. The [combined check](work/gazania/tests.log) passed all 14 tests, including the build tools and progress report. Continue with the army matchup script, battle 235, including live captains and the soldier counters.

The initial Steam battle table screen found 128 rows with English, 25 with Japanese remaining in the English column, 87 numbered placeholders and 15 with no literal text after stripping controls. Validate against SFC pointers at FD:C000 before treating these as counts of active messages.

One agent. At staging the goal read 59,182,920 tokens and 129,359 seconds, up 140,630 and 875 since Camellia. The cumulative rate since the pause is 563,616 tokens per active hour. Story totals remain unchanged. Keep the 52% planning estimate until the remaining army messages have been inventoried.

## 2026-12-26 — Camellia, Phase 3 Commander Mode

[Gallery](work/camellia/index.html) · [Verification](docs/camellia.md) · [13 tests](work/camellia/tests.log). ROM f3861f3a and IPS cfa7df09 round-trip from Japanese v1.1. The 10 assisted battle sequences match on party, combat and random cursor samples. The title checks and two ordinary shortcut recordings also pass. Retain the rejected trials for the changed combat flag and the formation-zero branch. Continue with the army menu and messages. The previous 52% estimate stays in place pending the army inventory.

One agent. The checkpoint counters were 59,042,290 tokens and 128,484 seconds, up 164,218 and 1,112 since Gladiolus including the requested progress report. Field totals remain 1,418 distinct records in 550 scripts.

## 2026-12-26 — Workflow comparison through Gladiolus

[Speed report](work/cumin/progress.html#pace) · [Overall estimate](work/cumin/progress.html#estimate). At staging the cumulative goal counters were 58,878,072 tokens and 127,372 seconds. Since the pause that amounts to 1,344,511 tokens in 8,548 seconds, including the storage work. The rate fell from 1,743,089 tokens per active hour over the earlier goal to 566,242. We cannot isolate earlier story token use or infer weekly subscription costs. Using patch timestamps, Jonquil to Chamomile added 515 distinct field records in 5h 27m. Use that baseline when story work resumes.

The updated planning estimate is 51.8%, rounded to 52%. Only the battle and army estimate changed since Cyclamen, from 62% to 80%. The six battle builds close roughly half of the work previously outstanding there. The first assisted [Commander Mode fight](work/commander/0f4cb86f/options/10790.png) exposed Japanese headings, strategies and a formation redraw. It is preliminary evidence for the next build.

## 2026-12-26 — Gladiolus, Phase 3 battle notices and events

[Comparison](work/gladiolus/index.html) · [Details](docs/gladiolus.md) · [Thirteen tests](work/gladiolus/tests.log). ROM 0f4cb86f and IPS 72280771 passed the Japanese v1.1 round trip. Seven notices and 20 event scripts passed the assisted checks, including separate speech bubbles for Muse and the default and custom names after defeat. Defend matched all 2,800 samples. Continue with Commander Mode and army commands. Field coverage is unchanged.

One agent. Goal counters increased 386,319 tokens and 1,254 seconds since Honeysuckle including context. The system reported 313 GiB available after staging. The two new replay directories occupy about 23 MiB together.

## 2026-12-26 — Honeysuckle, Phase 3 growth and mastery

[Comparison](work/honeysuckle/index.html) · [Details](docs/honeysuckle.md) · [Tests](work/battle-levels/tests.log). The private fffd52d6 ROM and d8a3b323 IPS pass the Japanese v1.1 round trip. The first wider frame changed a later award. Skipping redundant background drawing and matching the original label costs restored the observed rolls and all eleven ending party blocks. The 20 growth images include all 14 messages. The new skill and ward reader supports 256 slots and passes twelve assisted comparisons. One agent, 71,986 goal tokens and 560 seconds through staging. Shared APFS storage and short captures kept more than 220 GiB free. Continue with the remaining combat messages and army controls.

## 2026-12-26 — Nasturtium, Phase 3 speech and item notices

[Comparison](work/nasturtium/index.html) · [Build details](docs/nasturtium.md) · [Tests](work/battle-loot/tests.log) · [Progress check](work/nasturtium/progress.log). The verified private 7e17a0a0 ROM and d8e55c2e IPS cover 306 spoken sources and 512 receipt and breakage combinations. Sixteen targeted tests passed plus the progress report. The ordinary Squall check matches all 2,000 samples. Two assisted breakage cases differ only by a party clock tick. The first placement trial missed the two 40-pixel margins. The final one matches both. Check remaining growth, acquisition, battle and army notices next.

Storage intervention during this checkpoint. The Mac reported 23 GiB free and work accounted for 366 GiB by directory totals. The build folder measured 644 MiB. Transparent compression saved 36.95 GiB over 15,937 traces. APFS copies covered 5,806 matching generated files totaling 130.62 logical GiB. Each copy was checked before replacement. The machine reported 223 GiB free at the end, including an unrelated game removal reported by the owner. Shared blocks mean the logical count cannot establish exact physical savings. No test, report or original source was discarded. Four [storage tests](tests/test_trace_space.py) cover corruption, repeat compression, independent edits and path exclusions. The [recording policy](docs/workflow.md#recording-storage) includes automatic compression for future Mesen captures.

One agent. Goal counters moved from 58,241,554 to 58,419,767 over 1,398 seconds including storage and context. They do not measure subscription usage. Field coverage stays at 1,418 records in 550 scripts.

## 2026-12-26 — Snapdragon, Phase 3 command lists

[Comparison and source directory](work/snapdragon/index.html) · [Build and rejected timing trials](docs/snapdragon.md). ROM e5ec11ed and IPS 2b6e0b59 verified from Japanese v1.1. 54 local links resolve. All 403 sources pass, including the separate Pincer entry. Shared artwork covers 251 rows. 18 assisted examples, ten shortcut restorations and all six input sequences pass on the final image. First-fight state and subsequent target input frames match. Only the two clocks vary by one tick in 489 of 5,220 samples. [16 tests](work/battle-lists/checks.log) passed.

One agent. Goal counters from 58,178,593 to 58,241,554 over 590 seconds through staging. Shared checkpoint publishing now covers review, checks, export and the report. Next finish spoken announcements and the other outstanding battle and army readers.

## 2026-12-26 — Buttercup, Phase 3 battle move titles

[Before and after](work/buttercup/index.html) · [Build notes](docs/buttercup.md). ROM 981749b5 and IPS 52481080 verified with 53 local links. One reader now serves 576 slots for player, enemy and formation moves. Review the source exceptions in [the editing list](docs/editorial.md). The 23 assisted captures cover both sides. The ordinary Defend turn reached the same ten combat states. The last arrived four frames earlier with matching clock offsets. [13 tests](work/battle-moves/checks.log) passed.

One agent. Goal counters through staging moved from 58,126,064 to 58,178,593 over 489 seconds. Field records and scripts are unchanged. Next cover selectable commands separately from action titles.

## 2026-12-26 — Cornflower, Phase 3 enemy names

[Comparison and full list](work/cornflower/index.html) · [Checks and boundaries](docs/cornflower.md). ROM 29e53a8c, IPS ea8fadef and 53 local links verified. Both panels now draw all 320 slots from shared artwork and existing exceptions. Ten targeted checks passed. The ordinary forest fight agrees for 2,800 frames. The assisted fight with two longer labels preserves combat states and the result. The final forest pictures match different previously verified lighting phases. The first extended fixture crossed into a different random fight. The combat check now ends at victory.

The change adds 299 upper target slots beyond the eight older exceptions plus 13 numbered placeholders, and covers the lower positions using the same graphics. No new field records. Goal counters rose from 58,018,936 to 58,126,064 over 849 seconds through staging. One agent and focused Mesen only. Next cover remaining shared battle readers and the army interface.

## 2026-12-26 — Cyclamen completes the Phase 2 inventory

[Field menu playtest](work/cyclamen/index.html) · [Coverage](docs/cyclamen.md) · [36 tests](work/cyclamen/verified.log). ROM fb0cbb19 and IPS 585c5ee3 round-trip from Japanese v1.1. The gallery has 33 local links and images. The first progress check ran before the build notes existed. With that link in place the entire selected suite passed. The historical menu screens and the Celandine additions carry forward.

All 50 distinct starting skills are accounted for, including Leonid’s four outside the help directory. The first draw check exposed an unrelated scratch byte in the high half of the character count. The final reader uses the low byte. The first Warehouse digit test used the Inventory graphics bank and produced corrupt lettering. The correction uses the active bank. Eight assisted Mesen pairs now agree on 13,763 states and 194 party snapshots, including store and retrieve. Hardware and full gameplay stay deferred.

The [weighted estimate](work/cumin/progress.html#estimate) moves from 44% to 50%. Closing tools and menus accounts for the entire change. Field totals did not move. One agent from Celandine through verification, 133,856 goal tokens and 886 seconds including investigation and context. These counters do not measure subscription usage. Continue with Phase 3 using the Cyclamen pair.

## 2026-12-26 — Celandine menu checkpoint

[Comparison](work/celandine/index.html) · [Verification](docs/celandine.md) · [Evidence](work/celandine/verified.json). ROM 78371768 and IPS 80c31876 verified from Chamomile. [70 checks](work/celandine/checks.log) passed, the gallery resolves 61 links and the patch applied to Japanese v1.1 reproduced every byte. The combined tests use ten targeted Mesen runs across Events, Equipment and Formation plus a repeated solo fade. One agent. No route or hardware sweep. The owner approved direct translation of SFC-only text with Steam terminology and an editing log.

The [inventory](work/menu-inventory/index.html) and tests cover the native help directory. The new work is 36 objectives, heading, footer, 21 formation choices sharing 15 descriptions, Equipment Page and the shared Full warning. See the [editing list](docs/editorial.md). Counters through staging moved from 57,586,800 to 57,885,080 tokens and 119,139 to 121,346 seconds, including inventory, context overhead and timing work. This does not measure subscription usage. Field coverage is unchanged.

Phase 2 continues. [Leonid’s starting record](work/menu-leonid/78371768/1260.png) exposed Japanese IDs 212–215 in Skills after staging. Resolve them and recheck the remaining menu exceptions before closing the phase.

## 2026-12-26 — Phase 1 complete, Phase 2 inventory next

The owner replaced the goal text and resumed with the approved order. [Phase 1 report](work/phase1/index.html) · [Bank map](work/phase1/cartridge.json) · [Fast checks](docs/workflow.md#offline-checkpoint). No cartridge changes. The current playable pair remains Chamomile, dd28897e and 2a0fa44c. A guarded rebuild from Pomelo and the shipped IPS applied to Japanese v1.1 both reproduce all 8,388,608 bytes.

[Forty retained tests](work/phase1/retained.log) cover Japanese reconstruction, patching, Bold packing at all 16 starting phases, names, substitutions and paging. [Five targeted checks](work/phase1/verified.log) cover the shared build procedure, source and overflow failures, pool ownership and the Larch skill-cost transfer. The four changed bytes at 45:630A are that transfer. All 145 help entries and all 86 dialogue glyphs agree. These tests reuse emulator evidence. No new full routes or hardware runs. Spacing review stays in [the polish log](docs/spacing-review.md).

The four field pools contain 309 scripts including nine calls that keep the original selector. There are 118,248 candidate bytes in disjoint runs, with 2,120 at most in one run. Recheck actual callers when allocating. The owner’s deferred trials retain reservations. Other mirror banks are unclassified for allocation. Counters from resume through report validation moved from 57,533,561 to 57,586,800 tokens and from 118,824 to 119,139 seconds. This measures infrastructure work and includes context overhead.

## 2026-12-26 — Phase order approved, goal still paused

On resume, follow the [approved order](PLAN.md#approved-work-order) and [workflow](docs/workflow.md). Start with the [Phase 1 baseline](PLAN.md#phase-1-on-resume) on Chamomile dd28897e. Use one agent at High by default. No further story, menu or combat work until its phase. Keep existing proofs and experiments intact. Pause after story implementation for owner discussion before full validation and editing.

The original goal references PLAN.md. Its stored wording cannot be edited through the available status controls. The updated plan records the owner's later directions. The paused counter reads 57,533,561 goal tokens and 118,824 seconds. Take another reading on resume for the checkpoint comparison. Planning changes only. The playable files are unchanged.

## 2026-12-26 — Chamomile staged

[Gallery](work/chamomile/index.html) · [Evidence](work/chamomile/verified.json) · [Build](docs/chamomile.md)

Verified dd28897e and IPS 2a0fa44c on Pomelo. Both landing routes agree across 24,445 samples and 18 pictures after an assisted ship battle. The two warnings match their standalone controls over 3,381 samples each for default and edited names. All four earlier 4C0 passages remain intact. Nine additional Steam records, three additional scripts and 196 new markers passed the combined checks, including 27 save reloads and the patch round trip. The gallery link test passed. Pomelo passed 23 follow-up tests.

Owner requested a pause after the ship checks for workflow discussion. Do not start a new batch until resumed. No workflow trial yet. The review from Jonquil to Pomelo found 506 distinct records added in 28 builds, 756 save reloads and 28 Thomas replays. The four files per build for composition, staging, report and test total 6,218 lines. These measures do not quantify billed usage. Launch is a separate verified ferry experiment. Further Faros, dolphin and Waxflower work is exploratory. The unopened account-label experiment in tools/teak_accounts.py stopped at an address ownership check before producing a ROM. Choose smaller free regions before resuming that study.

## 2026-12-26 — Pomelo staged

[Gallery](work/pomelo/index.html) · [Evidence](work/pomelo/verified.json) · [Build](docs/pomelo.md)

Use tools.pomelo.read() for 8a793e05 and IPS 5b291235 on Cherimoya. Vanguard adds 18 records in 15 scripts. All 393 new markers appeared on screen. The 26 pairs covered 59,681 samples, 29 panels, the pub choices and both unlocks. Murder and at-sea branches use assisted flags. Bank 73 now has 3,271 markers. The two unarmed rows passed 4,615 paired frames, 1,256 with changes in the allowed areas. Sixty-six assisted requests cover draw and cancellation. Some synthetic calls shift within one frame. The two controller attacks, restores and rapid switching preserve combat state. The native split refresh can briefly show a mixed line. Thomas matched across 137,415 samples plus a later 66,609-sample comparison with 60 pictures. Save reloads, routing, the reader and exact patch application passed.

## 2026-12-26 — Cherimoya staged

[Gallery](work/cherimoya/index.html) · [Evidence](work/cherimoya/verified.json) · [Build](docs/cherimoya.md)

Use tools.cherimoya.read() for 00475eb3 and IPS a51bbcba on Cassava. Ship events 4BE and 4BF add five Steam records and 97 markers, bringing bank 73 to 2,878. Ten ship visits agree across 9,876 samples and 30 pictures. Both routes preserve the ship rumble, party changes and return to control. The business title and Steam system 1310 prompt use the live name. The account labels and most of the minigame remain untranslated. Fourteen company types are provisional for polish. Mesen covered 28 combinations, 19 name tests, both cursor wraps, cancel and nine steps to the first contribution. A regression rejects stray ink from the longest name and ending. The combined build also passed the Thomas, palace, 27 reload, selector and reader checks and exact IPS reconstruction. Cassava passed fifteen follow-up tests.

[The Cherimoya effort review](work/cumin/progress.html#estimate) moves the working estimate from 38% to 44% with the same weights. Since Iris the playable field ledger grew by 723 distinct Steam records and 295 scripts across 34 builds. The 5,997 indexed source records include remaster content and partial matches. The estimated 22% story effort is a judgment. The older Rosemary and Chervil reports retain their historical estimates. Cherimoya passed 18 follow-up tests, then seven more after the report change.

## 2026-12-26 — Cassava staged

[Gallery](work/cassava/index.html) · [Evidence](work/cassava/verified.json) · [Build](docs/cassava.md)

Use tools.cassava.read() for c5e6b041 and IPS ba709ddd. Wilmington adds 18 Steam records across eight scripts, tested in 18 paired visits. Julian’s assignment, the shared farewell, the captain’s quarters and the noise below add five more across four scripts. All 33,379 escort samples and 35 pictures match the standalone trial. The extra mash tap is two ticks early and the following tap works. See [the timing notes](docs/cassava.md). Bank 73 has 2,781 active marks. All twelve Cardoon follow-up tests passed. The separate Company experiment 3e0841f4 passes [nineteen name cases](work/teak-trade/names/index.html), and the money, render times for unaffected messages and fixed text panels agree through Hans Trading.

## 2026-12-26 — Cardoon staged

[Gallery](work/cardoon/index.html) · [Evidence](work/cardoon/verified.json) · [Build](docs/cardoon.md)

Use tools.cardoon.read() for fa1a9ffc and IPS 0609322a. The corrected Broadsword passed 166 Mesen draw pairs and 1,643 Snes9x video pairs. The long Thomas control matches Purslane across 137,415 ticks. The extension from 103,162 through 169,770 matches every sample and all 60 pictures. Retain the separate [failed dispatch](docs/bergamot.md) for diagnosis. All 13 Gentian follow-up tests passed. Business development currently shows [JulianA](work/teak-trade/question/dba08de5/add/board.png) in the prompt and two Company headings. The separate business experiment is still pending additional suffixes, timing and custom-name tests.

## 2026-12-26 — Gentian staged

[Gallery](work/gentian/index.html) · [Evidence](work/gentian/verified.json) · [Build](docs/gentian.md)

Use tools.gentian.read() for d654ff7d and IPS 47dabdcb. Four workshop conversations add 12 records with all eight speaker choices in a single helper. Keep internal 76E out of coverage. The 36 paired replays include assisted recruitment and save-state returns. A fresh Stanley save matched across 8,192 bytes and loaded successfully. Bank 73 has 1,995 marks. The first three Pidona choices passed navigation and fundraising. The prompt, custom names in business and headings still need work. See also [the held Bergamot variant](docs/bergamot.md). Hyssop passed eleven follow-up tests.

## 2026-12-26 — Hyssop staged

[Gallery](work/hyssop/index.html) · [Evidence](work/hyssop/verified.json) · [Build](docs/hyssop.md)

Use tools.hyssop.read() for ec788a41 and IPS 63360420. Six ship scripts bring nine new records and two earlier captions. Bank 73 now has 1,307 marked positions. Six routes match the standalone image over 16,330 frames, including an immediate repeat conversation. Twelve ticks separate two map transitions in 4BA. Control returns on the same tick. Retain the full original waits and note Steam IDs 48232 and 48240 for editing. The [polish log](docs/spacing-review.md) lists the reading intervals. Tamarind passed fifteen follow-up tests. From Hyssop, tools.replay_storage uses independent APFS clones for identical palace evidence only after fresh captures and full byte comparisons.

## 2026-12-26 — Tamarind staged

[Gallery](work/tamarind/index.html) · [Evidence](work/tamarind/verified.json) · [Build](docs/tamarind.md)

Use tools.tamarind.read() for 64b0a1b4 and IPS 1e42777c. Sixteen new Steam rows in twelve Stanley scripts passed 25 paired replays and 27 panels. Bank 73 contains 1,110 marked positions. All 137,415 Thomas samples match Purslane after withholding Broadsword. In the rejected 6d0d301c, B44 broke at 58,500. Preserve that recording for diagnostics. The isolated Pidona [menu trial](work/teak-trade/index.html) 8c0da320 matches both normalized message traces and passes three regression tests. It is not included. Purslane passed ten follow-up tests.

## 2026-12-26 — Purslane staged

[Gallery](work/purslane/index.html) · [Evidence](work/purslane/verified.json) · [Build](docs/purslane.md)

Use tools.purslane.read() for e87d14f2 and IPS 39514cb4. The first import resolves Cumin before the parent chain to keep the default Python recursion limit. The 11 Faros scripts add 15 records, including assisted war outcomes. The 23 paired visits check 41 panels, 325 marks and 65,537 samples. There are 7,069 marks in 75, 804 in 73 and 335 selector additions. All 735,749 routing probes and 27 reloads passed.

The revised [palace fallback](docs/campanula-palace.md) keeps the old B4A behavior. All ten prior palace recordings agree. The 18 ordinary sword lists have two new commands and the assisted Mesen suite covers 135 requests. Both short Thomas logs match their longer counterparts. Their 529 changed samples include 475 already counted relative to Cumin. The updated total is 2,191 with no gameplay differences. Moss passed ten follow-up tests.

## 2026-12-26 — Moss staged

[Gallery](work/moss/index.html) · [Evidence](work/moss/verified.json) · [Build](docs/moss.md)

Use tools.moss.read() for dec615fd and IPS c0420d93. Bank 73 holds the two cave scripts and both hesitant responses. The 804 markers bring the combined selector and marker test to 735,749 probes on 3,072 selectors. Each older edge sweep uses the active script marks for the added banks. Bank 75 keeps all 6,744 marks. The new reader has a second independent 147,912-case sweep. All 27 reloads passed.

The [dark-room comparison](work/moss/index.html) verifies 20 variations and 31 initial probes. Raw controls differ on some lamp and prompt frames and one timer tick for three Julian spellings. The aligned controls all match. Compared with the separate English experiment, cumulative Moss agrees in 630 pictures, all 175,660 gameplay and input samples and every captured byte outside 14 stack addresses. The 43 records in four scripts replace two earlier partial translations. Acacia passed ten follow-up tests.

## 2026-12-26 — Acacia staged

[Gallery](work/acacia/index.html) · [Evidence](work/acacia/verified.json) · [Build](docs/acacia.md)

Use tools.acacia.read() for b1499166 and IPS 9194e7d9. Three groups add 33 records in 21 scripts. The selector sweep covers 320 additions with 6,744 marks in 75 and 2,027 in 4F. All 670,213 probes and 27 reloads passed. The edge tests now derive the expected hit at 75:0FFF from the active Ryblov marks. The price reader retains the FE/FF name entries. The corrected default-name branch targets 67:A34D. See [the checks](work/acacia/index.html#names) across 93 assisted pairs. Reserve 75:EF58–F8F7 for this work.

[Lily](docs/lily.md) and Amaranth stay experimental. The first new sword layer changes Katarina’s B4A trace. Its four diagnostic tests preserve the failure and exact screen match. Acacia omits this code and validates the complete previous battle reference. Daisy passed nine follow-up tests.

## 2026-12-26 — Daisy staged

[Gallery](work/daisy/index.html) · [Evidence](work/daisy/verified.json) · [Build](docs/daisy.md) · [Court](docs/larkspur-return.md)

Use tools.daisy.read() for c475dc0a and IPS f845c847. The rebuilt 56C no longer needs the Geranium block or its 107 markers. Restore both from Fuchsia and replace its profile with the two chest entries. This leaves 6,002 markers in 75 and 299 direct additions. The two palace scripts and two chest scripts add seven unique active records. Sixty assisted chest pairs and fourteen palace visits pass, together with 27 reloads and 670,213 routing probes. Eleven focused tests passed. The earlier Violet follow-up passed nine tests.

Zinnia cea10980 is excluded. The second sword command gate triggered on an earlier Julian row. Its Thomas replay disagreed at 80,950. Check the later campanula_order version against earlier command lists, the complete palace and all name and save controls. Keep the buyer’s new FD digit token in a separate experiment until the two existing FE and FF name paths have been rechecked.

## 2026-12-26 — Violet staged

[Gallery](work/violet/index.html) · [Evidence](work/violet/verified.json) · [Build](docs/violet.md) · [Rescue](docs/larkspur-rescue.md)

Use tools.violet.read() for f6df97cf and IPS ef18c58a. Five scripts add 354 marks and 12 active records. The paired rescue matches the independent trial across 18,117 samples. Eight guard visits cover 36,624 samples and all 134 new guard marks. All 27 reloads and 670,213 routing probes passed, plus eight focused tests. The Geranium follow-up suite passed nine tests.

Tulip 33447807 remains a failed experiment. The five-cell reader changed the return register in Khalid’s B49 fight at 52,746 and the subsequent campaign diverged. Its weapon edits do not belong to Violet. [Zweig’s draw](work/zweig-gate/draw/index.html) also changes on an override pointing directly to the original Japanese script. Only 5CF and 5D2 are active. Keep 5CC separate. In 5D2 the ellipsis stays in the same bubble. The final hold changes from 68 to 62 samples to preserve the original movement.

## 2026-12-26 — Geranium staged

[Gallery](work/geranium/index.html) · [Evidence](work/geranium/verified.json) · [Build](docs/geranium.md)

Use tools.geranium.read() for c95ce86d and IPS b8f64cc8. The six scripts add 365 marks and 15 active Steam records. The combined trial matches the seven cave runs at f78965a1. The 24 paired chest checks include five refusals and three exact matches to the alternate fireplace frame. All 27 reloads and 670,213 routing probes passed. The previous Fuchsia follow-up suite passed nine tests.

[Zweig explanation and refusal](work/zweig-gate/safe/index.html) pass in isolation on Fuchsia. The first explanation leaked an extra 00 after 5CF because its selector included the storage separator. Use the event end saved before appending the separator. A separate 5CC trial matched menu frames but changed the randomized bracket. The original draw reads 2137, 213E and 213C in C5:F66A. Keep registration out of the combined image while investigating. The B74 plural helper still adds 達 after setting just F319 to 1, so a party-count edit alone does not prove a solo route.

## 2026-12-26 — Fuchsia staged

[Gallery](work/fuchsia/index.html) · [Evidence](work/fuchsia/verified.json) · [Build](docs/fuchsia.md) · [Monika](docs/larkspur-monika.md)

Use tools.fuchsia.read() for 973a2030 and IPS a116d720. The 19 records touch nine scripts, including the earlier translation in 4A0. All 670,213 routing probes and 27 reloads passed. The three sets of emulator comparisons cover 101,208 paired samples. Monika’s palace branch uses assisted party roles and retains Julian’s room sprites. Eight voices at the Pidona door use four different story stages. The two routes to Westos Forest and the one to Kyrdlund grant the map on the same samples as before. The bar opens its menu at 29,417 in all four cases.

## 2026-12-26 — Dianthus staged

[Gallery](work/dianthus/index.html) · [Verification](work/dianthus/verified.json) · [Build](docs/dianthus.md) · [Brunnera](docs/brunnera.md)

Use tools.dianthus.read() for 7e842e8f and patch a962da74. The forest and dream overlays add 447 marks and 16 Steam records. The three original English lines of 49F stay in place so four selectors change but only three more scripts count. The combined controls use forest-complete for both callers and the original Delphinium doorway for the assisted Muse encounters. Periwinkle passed its additional nine tests. Dianthus passed 16 focused tests, the combined gallery check and 27 reloads.

Brunnera first revealed 25 early red Goblin targets on the cold Thomas route. The legacy control originally expected 1,537 whole-memory changes relative to Cumin. The extra 600 came from exactly 25 groups of 24 frames, so the first staging attempt stopped. The second requires the entire 137,415-sample control on each image to match that image’s longer replay prefix. It checks every changed row against the 25 measured intervals before accepting the new total of 2,137. No allowance for other changes. Six unused formations show a one-scanline difference in the Mesen test. Keep those cases in the final timing pass.

## 2026-12-26 — Periwinkle staged

[Gallery](work/periwinkle/index.html) · [Verification](work/periwinkle/verified.json) · [Build](docs/periwinkle.md) · [Monika](docs/larkspur-quarters.md)

Use tools.periwinkle.read() for 6b0e76f3 and IPS 9815c676. The three groups add 432 marks and 34 active records in 17 scripts. All 27 reloads, 670,213 probes, 15 focused tests and the report check passed. The previous Delphinium follow-up suite passed 14 tests.

Verbascum 2d72e7f2 adds one more draw delay than the initial diagnostic on all seven menus. This restores every choice clock. The 36 one-frame taps distinguish longer greetings at Great Arch and Zweig. Record the alternative trip to Ache with an earlier shot because two stationary arrival images trigger the recorder’s repeated-frame guard. The two story writes in 8BC happen during the extra pages. Only the two documented nibbles differ until the closing pause. The paired pub tests include repeat visits. Later work on 49F should treat the palace comparison as the control.

## 2026-12-26 — Delphinium staged

[Gallery](work/delphinium/index.html) · [Evidence](work/delphinium/verified.json) · [Build](docs/delphinium.md) · [Lance](docs/larkspur-lance.md) · [Travel plans](docs/larkspur-cross.md)

Use tools.delphinium.read() for 2988228b. The IPS is 322f3622. Four groups added 606 marks and 35 active records in 12 scripts. Exclude 49430, 49798 and 49830. The combined controls verify 36 pub visits in Loanne and 13 pairs for Pidona and Yarmouth. All 670,213 probes and 27 reloads passed. Fourteen focused tests and the combined report check passed.

Hyacinth 1d17f520 put the Lance grant at 41,461. Reducing the padding to three skips restores 41,460 in 5853dd32 and Delphinium. Recreate the reference fire frame with tools.hyacinth_check.fire() on a fresh capture set. The extra press for the Steam page turn leaves 32 pixels one frame behind with no other exit difference. Child contact occurs at 40,554. The later trader and repeat discovery use assisted flags. The unchanged Pidona reply 8B9 is a separate target.

## 2026-12-26 — Carnation staged

[Gallery](work/carnation/index.html) · [Evidence](work/carnation/verified.json) · [Build](docs/carnation.md) · [Thomas and Sarah](docs/larkspur-table.md) · [Haworthia](docs/haworthia.md)

Use tools.carnation.read() for 4acd8f5f. The patch is 0de9591a. The combined overlays give 24 additional active records in six scripts. Count 19 for 484 and leave the two pure stops out. The ordinary rescue skips 484, so this build also checks five separate visits and the recruitment flag. The new Pidona street branch tests and 260 changed battle frames passed. All 29 assisted speech cases and 27 save reloads passed. Alyssum finished 24 additional regression tests after its 14 focused tests.

## 2026-12-26 — Alyssum staged

[Three locations](work/alyssum/index.html) · [Results](work/alyssum/verified.json) · [Build](docs/alyssum.md) · [Fullbright](docs/foxglove.md) · [Loanne](docs/larkspur-pub.md)

Use tools.alyssum.read() for c750043a and IPS 203a0128. Forty new records and 18 scripts include the first business contract, two bartender menus and the town conversations. The shared controls passed 670,213 routing probes and 27 reloads. Fourteen focused tests passed. The new combined control checks use a shared recording function for subsequent batches.

Lupine’s first Seahawk menu opened four ticks early. Four additional draw steps restore tick 29818. The controlled 622 and 623 branches read the low nibble of F46A plus D9 divided by two. Set F4D6 to 04 at the assisted checkpoint to take 621 and 628. Both party outcomes at this bar leave two companions together. Loanne separately tests losing a companion. The final fire comparison uses an additional two-tick offset capture. The source scan of the original map records and event bodies still leaves the pub scripts 634 and 635 unexplained. No extra caller was inserted. The Myules clue is logged in docs/editorial.md.

## 2026-12-26 — Calendula staged

[Comparisons](work/calendula/index.html) · [Results](work/calendula/verified.json) · [Build and verification](docs/calendula.md) · [Daphne timings](docs/daphne.md)

Use tools.calendula.read() for beecfab8. The IPS is af6a50a1. Four assignments add six records and 80 markers. Each layer has its own control and both composition orders produce the same image. The 169,771-tick power-on walk and 111 assisted combat pairs include the recruit fallback. The compact 56-pixel Firespit box preserves the flame. Reject 21d4ccbc and the earlier aligned diagnostic because an out-of-range BNE skips two fallback requests. Use tools.daphne.compact only. The first verification began before legacy save capture finished. Both recorder jobs finished cleanly before the successful full rerun. The shared field checks now take explicit expected marker counts.

## 2026-12-26 — Flax staged

[Full gallery](work/flax/index.html) · [Combined checks](work/flax/verified.json) · [ROM, IPS and reproduction](docs/flax.md)

Flax 644a4cda adds 35 distinct records and 13 scripts. The 25 first-visit records include six already counted. Bank 75 now serves 54E and 521–526. Both halves use the existing live-name path. Town lines add 272 markers in 4F. The other 13 visitor checks against Lavatera kept all 76 panels. The power-on replay includes the introduction, three fights and the return to Old Town. The first route repeated a screenshot after enemy movement diverged. Only the return walk after the third victory needed adjusting. Each entrance state reproduces its own route on both builds. Separate the seated test at 150060, when the walk starts moving north. The earlier development logs remain for reproducing the original trials.

Use tools.flax.read() as the new parent. Rebuild with tools.flax.build(). The evidence for the new bank includes 670,213 routing probes, a 27-reload save matrix and the IPS round trip. Check the four assignment scripts against a control with the battle work already applied. Check the battles against a control with the assignments already installed.

## 2026-12-26 — Lavatera staged

[50 captures](work/lavatera/index.html) · [Results](work/lavatera/verified.json) · [Build](docs/lavatera.md) · [Taftan flag and speaker checks](docs/taftan-square.md) · [Battle timing](docs/dogrose.md)

Use tools.lavatera.read() as the verified parent. Lavatera 41ea470e and IPS e9fb2e9f add 18 records and 13 field scripts. The combined build matched the earlier 553 and Loanne trials over 46 paired visits. The nine new speaker references use a guarded fallback. The 4F checks now cover 1,755 markers. The Dogrose comparison runs both versions with the dialogue included and reaches both encounters. The paired field evidence, 27 save reloads and IPS round trip passed. The first verification ran ahead of the save recordings. The complete rerun passed after they finished.

### Bank 75 trial and Thomas’s story

The first reader slowed misses in bank 43. The revision branches on carry from the EF comparison and leaves the EF and higher paths at their old timing. Both halves use 6B:0B24 for live-name templates. [Mesen results and both sets of 14 Help replays](work/cosmos/live/results.json) cover all cursor values, blank and full bitmaps and 165 marks in each half. Keep this separate from Lavatera until exercised on real dialogue.

The first 54E draft drew white blocks for the name and wrapped full-width lines twice. The revised trial routes through the live-name compositor. Removing an extra window clear before 66437 fixed stale tiles when the children interrupt. The two torch animations match the earlier cartridge four frames earlier at 146320 and 147420. work/firefly/timed is the isolated comparison on Nigella. All 132 panels and 42,332 paired gameplay samples passed. Recheck on Lavatera including 553. The [town conversations](work/foxglove/residents/index.html) are also ready for a combined trial. Hardware remains deferred.

## 2026-12-26 — Nigella staged

[Comparison](work/nigella/index.html) · [Results](work/nigella/verified.json) · [Checks](docs/nigella.md) · [Spacing](docs/spacing-review.md)

Use tools.nigella.read() as the next parent. Nigella d5c3071f and IPS e50bfee3 add 25 distinct Steam records across 11 additional scripts. We changed 12 scripts in total. The earlier two replies in 554 count once. Steam 52332 in 447 leaves the short-window queue, now 152 candidates in 71 scripts. See [Old Town](docs/foxglove.md) and [Loanne](docs/orchid-staff.md) for the isolated layers. The data-only join uses 702 new markers in bank 4F. Mesen checked 74,184 cursors and 276 name edges.

The [rescue](work/nigella/index.html#palace) uses both builds’ own opening recordings with no actor or flag edits. tools.gon_run.inputs() includes controller chords for the jumps. Resume at work/nigella/d5c3071f/journey/trial/s169770.bin with the corresponding trial.keys prefix and w169770.bin. Thomas has returned to map 010 with 2,624 aurums. Check Charl, エイミング, かまいたち and 鬼火 on the way there. The alternate 553 visit, 54E, 44F, Taftan square, and the Dogrose battle trial remain outside this build.

### Orchid source recovery

While creating the palace staff tool a parallel edit overwrote the existing untracked tools/orchid.py. The original Python source was unavailable. We reconstructed it from the surviving assembly, checks, notes and neighboring code. The new work uses tools/orchid_staff*.py. All 25 earlier regression tests passed. A fresh replay produced the original 56a51c759e6b7166cd17249e84ca5adcb1f7faff31eb2b7eefeab8d000d22080 image. Both sides’ screens.z, memory.z and boss.tsv matched work/orchid/final byte for byte. See [fresh checks](work/orchid/recovery-replay/results.json). This verifies the recorded behavior. It cannot establish textual identity with the lost module. Check existing filenames across the entire workspace before a new namespace and create new files exclusively.

## 2026-12-26 — Anemone staged

[Paired screens](work/anemone/index.html) · [Checks](work/anemone/verified.json) · [Route and source](docs/anemone.md) · [Spacing log](docs/spacing-review.md)

Use tools.anemone.read() as the verified parent. Anemone b23a108e and IPS d1c530d5 add seven Steam records across 57C, 57D and 57E. Field coverage is now 949 records across 345 scripts. The 4F marker count is 360. The next aligned position is 4F:8B80. The 17 [release checks](work/anemone/release-tests.log) and six [progress checks](work/anemone/progress-tests.log) passed.

The batch started around 02:36 EST. An initial forced 57C in the bedroom produced a black screen because 10 01 needs the palace map. The controller route reached the actual palace exit around 02:42. Step 6 revealed 57E and Steam 52828. The first trial moved Thomas back three frames late. The final script starts the movement between the seventh and eighth English blocks and now matches all positions and movement times. Both sides return control at 141196. The two cold runs, three palace exits and eight assisted replies were followed by full compatibility tests from 02:46 until staging around 02:50. No owner wait.

Use tools.anemone_palace.approach() for the palace. Continue from frame 140762 with stage 6 for dungeon exploration. The bedroom tests give a child the native 57D interaction. They do not cover reaching Gon inside the palace. Both 57C returns and the 57E refusal are real gate triggers. Charl’s English thanks keeps all three Steam pauses, adding two advances at 141190 and 141370.

The [palace exploration](work/anemone/path/replay.py) reproduces the entrance hall on Anemone. It changes only F4C5 to 46 at the checkpoint. Go up until 142471, wait 90 frames and follow the recorded left staircase past the enemies to map 019 at (104, 168) by 143029. [Hall checkpoint](work/anemone/path/staircase/t143044.png) · [inputs](work/anemone/path/staircase.keys). The top of the left stair appears to stop at (192, 104). Explore the east side or the central route. The earlier scratch probe in work/anemone/path/probe.py loads Petunia, so use Anemone for new traces.

## 2026-12-26 — Petunia staged

[Comparison](work/petunia/index.html) · [Evidence](work/petunia/verified.json) · [Battle timing](docs/bluebell-battle.md) · [Build and tests](docs/petunia.md)

Use tools.petunia.read() as the parent. Petunia c403c1ce and IPS b742c8d6 add 47B and seven Yarmouth battle placements on Aster. The fields now cover 942 Steam records across 342 scripts, up 39 records in nine more scripts since Jonquil. The corrected overlay isolates the two Bluebell failures. The previous palace recordings and the 214,724-frame Sarah approach agree. Both layer orders agree. All 6,067 continuation frames across three visits preserve gameplay. The 200 changed battle frames and seven CPU samples during transfers are recorded. Keep the mismatched battle requests that cross one scanline in the regression suite.

The 4F bitmap now contains 159 marks. The next free script byte is 4F:8714. Reserve through 6B:0CBF for live Sinon. A bank comparison at 54:2180 uses the existing accumulator on the way to 55:6003. Mesen verified 824 cases plus the name and marker sweeps. The integrated replays began around 02:28 EST and the ROM and IPS were staged around 02:33. The 27 reloads passed. Owner spacing review is deferred to polish.

The [18 focused tests](work/petunia/release-tests.log) and [three progress tests](work/petunia/progress-tests.log) passed. For the next Old Town investigation, trace the callers of 57C at FB:8370 and 57D at FB:83E4. The candidate list shows 52726, 52731 and 52741 but omits the timed 52739 ellipsis, the eight hero variants in 52747 and the nearby 52698 thanks. Check the interpreter’s 0B substitutions and all speakers before counting the exchange.

## 2026-12-26 — Aster staged

[Review](work/aster/index.html) · [Full comparison](work/aster/c4c7c3e1/sisters/index.html) · [Verification](docs/aster.md) · [Layout choices](docs/spacing-review.md)

Use tools.aster.read() as the new reference. Aster c4c7c3e1, IPS d252f022, adds 47C and 47E on Heather. The pair adds eight Steam records, bringing coverage to 940 distinct field records in 341 scripts. The 214,724-frame approach matches on every frame and all 15 images. Eight controller continuations and six assisted name cases bring the total to 257,114 frames per cartridge. The name remains attached to the question mark across the stock, typed and extreme-width cases. The 128 text panels, 12 manual waits, two decisions and two companion paths passed.

Primula is active in this image. The 4F table in 74:41D0 has 144 marks. The one guarded 4F5C at 4F:85A1 chains from 6B:0A87 through 6B:0B00. The terminal stock jump is at 6B:0B1C. The reader at 54:20F4 takes the 4F template route through 6B:0B24. See [the study](docs/primula.md). The 276 new dispatch tests, all 4,713 earlier paths and both CPU sweeps passed. The save checks include nine writes and 27 reloads. No Bluebell battle changes are present.

The Sarah study began around 02:01 EST alongside Heather. The combined replay began around 02:16 and the pair was verified at 02:22. No owner wait. Use the recalibrated Sarah route in tools.crocus_sisters_run for future battle checks. Follow up on 47B and Steam 49652 and 49664 separately. Its native place code 3B 0A at FB:29F3 inserts Sinon. Keep both branches to 47C and replay both companions.

## 2026-12-26 — Heather staged, Bluebell held

[Heather gallery](work/heather/index.html) · [Results](work/heather/verified.json) · [Bluebell diagnostics](work/bluebell/index.html) · [Layout log](docs/spacing-review.md)

Heather 01cee513, patch 7ae1e040, uses the bedroom-only control from Bluebell. The final Shadow reply is 102 pixels wide on a single row. The previous attempt scrolled its first word away. The two FB entries retain the original guards. The five scripts add 14 active records, for 932 in 339 scripts. All 12 new room visits, 91 previous government visits, 4,713 dispatch cases, 10 palace comparisons, 12 workshop cases, Thomas’s kitchen, the outpost and 27 reloads passed. The full release procedure is in [Heather](docs/heather.md).

The first bedroom study began around 01:50 EST in parallel with Crocus. The corrected combination began at 02:05. Bluebell 046863d9 passed all 200 changed Yarmouth frames but shifted RAM in two palace recordings at 27,211–27,436. No observed party, clock, input or picture change on those routes. On Sarah’s route the first difference was at 59,817, the clock changed at 63,830 and the random cursor at 63,900. The same inputs later missed a turn. The intermediate Safflower trial reproduced the Bluebell forest trace including the missed turn with its additional reader installed. These are diagnostic builds only. The revised battle overlay must check the earlier 153D request FD:2DA6 and the 1597 fallback FD:0F00.

The separate bedroom run began around 02:15. The verified pair was staged at 02:21. The first general regression group passed 44 checks. No owner wait. The next speaker guard can chain at 6B:0A87. Hardware remains deferred.

## 2026-12-26 — Crocus staged

[Comparison](work/crocus/index.html) · [Proof](work/crocus/verified.json) · [Details](docs/crocus.md) · [New storage](docs/primula.md)

Crocus 78d4b0f5 and patch 280053e8 add 15 visible Steam records in 560 and 561 after excluding the earlier greeting and a bare pause. The original bank 43 copy stays intact. Six paired runs, 188,100 frames per side, 115 panels and the two alternate callers passed. A seven-frame input adjustment matches quest updates exactly on the main route. The shared-input test also checks the original timing through convergence.

Work overlapped from about 01:49 to 02:06 EST. The combined pilot started at 01:59. An initial cross-bank assertion at 02:04 failed on exactly two positive hits at 4D:B901. That is a new block in 561. The check now derives the 4D and 4F edge answers from the compiled positions while retaining all other baseline results. The separate [Primula trial](work/primula/final/index.html) reproduced all Help screenshots and has no effect on the Crocus count. No wait for owner decisions.

Investigation of 634 and 635 found no matching direct calls in the scanned F8 map data or the original event ranges. F8:05F8 is part of an ascending pointer table, and the hit in 554 straddles two instructions. An indirect route remains possible. The saved field traces instead exposed 47C in a Sarah branch at 79,620. Future work should retain custom names and test both recruitment answers.

## 2026-12-26 — Jonquil staged

[Comparison](work/jonquil/index.html) · [Evidence](work/jonquil/verified.json) · [Checks and reproduction](docs/jonquil.md) · [Spacing review](docs/spacing-review.md)

Use tools.jonquil.read() as the parent. ROM 9853717c and IPS c593adf6 join government 2901d9d7 and Robin 65fbaeba in either order. The two held cases from Marigold now pass. Net gain of 21 active Steam records in eight scripts brings the field totals to 903 and 333. The 43 product labels and three battle bubbles are separate. Normal access to the two exceptional item IDs still needs checking. The earlier unassigned proposal and deliberately invalid item IDs retain native lookups.

The government overlay retains native conditions in seven scripts and uses a guarded 4F5C only when a message is active. The tax refusal is the one new direct selector. tools.azalea_routes now checks distinct ranges and markers for both kinds of call. Seven native addresses, 631 new marker positions, all six previous 4F5C calls and 3,667 dispatch probes are covered. The current fallback is at 6B:0967. Future Fatima studies must retain this chain. The original standalone Fatima reader and shifts in work/vervain did not establish a matched downstream forest fight. Do not transfer their hooks into a playable build.

On the corrected trial, all 91 government cases reproduce the separate captures. All 53 earlier development purchases retain their complete traces and 318 pictures. The outpost test returns at 142,578 and matches all 15,700 frames. Robin preserves the previous filter, prior battle callers and all five earlier palace traces. The 27 additional palace samples match on CPU state and complete work RAM. Six artificial rejections shift by one scanline within the same frame. Real announcements retain 32 frames and the [chosen spacing](work/jonquil/9853717c/speech/index.html).

The fixes overlapped the Sundew work from about 01:24 EST. The combined pilot began around 01:41. Parallel recordings ran until 01:46. The private pair and comparison were staged around 01:47. No wait for owner decisions. The previous handoff and palace failures remain reproducible. For the next field groups, keep 560 separate until its automatic sequence is timed and check the pub pair 634–635 against the unconfirmed trigger in [Freesia](docs/freesia.md). Other battle sightings include Tumble FD:2DC4 and Warbat at actor 15A6.

## 2026-12-26 — Sundew staged

[Comparison](work/sundew/index.html) · [Results](work/sundew/verified.json) · [Checks and reproduction](docs/sundew.md) · [Held trials](work/marigold/index.html)

Use tools.sundew.read() as the parent. ROM 3c8607d7 and IPS 381dc034 include Pidona story c4e0de1c, dream 4e9d65c1 and Lightspeed 1d9c6c03. The three controls are 03399a03 without the bedroom changes, af4d0ffb without the dream, and c72a3eb5 without Lightspeed. Net gain of 33 Steam records and 22 scripts, reaching 882 and 325. The title counts separately. The two Pidona studies overlap on the walk and handoff. Their 361,378 frames per side include repeated visits. Six street conversations use ordinary controls. Flag-assisted visits cover the later quest, three answers, eight voices, the recruitment offer and party size. In 570 the extra drawing frame leaves the 132-frame hold intact. The translated handoff matches the independent dream trace through 145,499. The control’s four extra stack differences at that sample are checked explicitly.

Work overlapped Verbena from roughly 01:12 EST. The first combined image at 01:20, 4d5f1b84, changed earlier palace memory despite identical pictures. Removing the three speech bubbles restored all five focused replays. The second image at 01:26, 363577c1, exposed dormant government checks in 95E and 959. At 01:34, extending the outpost fight to 152,000 reproduced a 533-frame early return. The government-only control agrees with that failure. Both trials stay out of the build folder. The original Loanne tests stay strict. New tests in tools.marigold_council check all 15,700 frames, RAM samples and ten screens. The [spacing log](docs/spacing-review.md) keeps the preferred bubble positions for polish.

Sundew recording began about 01:35. Combined verification finished at 01:40 EST after replaying the earlier and new branches, checking the save matrix and regenerating both exports. The first verifier used the previous room’s exact memory differences during the new 570 handoff. The corrected comparison pins the changed direct-page byte and four stack bytes, plus the complete observed traces. No owner wait or hardware test. Continue with an active-message-only dispatch for the government and a narrower speech reader.

## 2026-12-26 — Verbena staged

[Combined gallery](work/verbena/index.html) · [Evidence](work/verbena/verified.json) · [Method and remaining issues](docs/verbena.md)

Use tools.verbena.read() as the next parent. ROM 613cb629 and IPS d05da320 contain House Claudius 5ae28cc3, Lotan ca136c10, development 1b334894 and Warbat 5fdc72f5. The builds omitting House or Warbat are 86fe5b00 and 531b28d4. The 11 household records and six development messages bring coverage to 849 active Steam records across 303 scripts. The 41 development items reuse their existing Steam names. Battle titles are separate. The 4D bitmap now has 2,567 marks. Household uses B9D0–C3A2. Development uses A310–AA4E and AB70–B002.

The Pidona study started around 00:36 EST, the kitchen investigation around 00:44 and the development and attack trials around 00:49. The first kitchen version passed long playback but failed a mode-16 synthetic fallback. The replacement limits the timing change among allocated text to 84B and guards every selector. The [reader study](docs/lotan.md) includes the synthetic timing exceptions. The first development replay cleared two unrelated bytes in both fixtures. The repeated 53 pairs preserve the original rating and return the same purchases and screens.

The combined pilot started at 01:03. The matrix ran from about 01:05 to 01:09. The first matrix check expected a separate bank folder. We recorded a second independent sweep there and verified it agrees with the one under repair. The bank-55 8FFF test correctly detected 16 extra master clocks in the inactive fallback. The new explicit kitchen profile checks that exact cost, every unrelated prior timing tolerance and the complete 57,360-case trace. It rejects any new selector in the affected unused span. Existing builds keep the prior clock test. Pass kitchen=True to the Quince probe and Iris matrix on Verbena descendants, run lotan_check.selector on the combined selector table, and retain the separate repair/clocks captures. No hardware or owner wait. Staging completed at 01:11. The 22 isolated repair, component and reader tests passed in 45.4 seconds. The final 12 integration, coverage and progress tests passed in 88.7 seconds. All three retained Cumin pictures and all four isolated repair pictures of the long Thomas run match the new captures.

Current follow-ups are Pidona Old Town, government threats and the separate right-aligned Lightspeed title and Robin announcements. Keep the earlier Fatima closing-page trial separate. The latest 42-bank experiments remain in work/lotan outside the accepted kitchen folder. Do not ship the earlier full or split variants. Keep the reported unassigned product case and the Japanese historical battle captions in the backlog.

## 2026-12-26 — Redbud staged

[Gallery](work/redbud/index.html) · [Combined evidence](work/redbud/verified.json) · [Verification](docs/redbud.md)

Redbud 27adfede and its IPS cca8899d follow Rosehip 559cf439. The build applies Domestic and Diplomacy a6160d53 to Rosehip, yielding 0f4889c5. Military yields 03a994bd. The Pansy name layer produces the final image. The field total rises by 54 distinct active records and 28 scripts to 832 and 293. Count the four new battle labels and disabled Steam event 54385 separately. The combined marker count is 1,331. The price and early B timing findings are in the verification notes.

Policy and Pansy began around 00:27 EST during Rosehip. Military work followed around 00:36. The combined pilot began at 00:46. The safety matrix ran from 00:49 to 00:53. An early export check stopped on a missing save receipt while that test was running. The complete run staged both files at 00:54. The first marker test assumed a separate markers55 folder. It now compares the four actual marker traces, with the separate high-edge fixture covering 55. The 35 component and offline tests passed in 40.9 seconds. The 13 combined, parent and progress tests passed in 96.8 seconds. No owner wait. These intervals overlap.

[Thomas’s replay](work/lotan/kitchen/index.html) identified inherited drift from the Lotus name handler. Keep the first attempt with the invalid fallback out of all builds. The narrower replacement in [Lotan](docs/lotan.md) preserves the current meeting and restores the kitchen timing. The remaining work includes the approved Fatima pauses and separate Nora timing review. Leave hardware validation deferred.

## 2026-12-26 — Rosehip staged

[Gallery](work/rosehip/index.html) · [Combined evidence](work/rosehip/verified.json) · [Verification](docs/rosehip.md) · [Quince reader](docs/quince.md)

Use tools.rosehip.read() as the next parent. The private ROM 559cf439 and IPS 7aa8aa3d include the corrected Quince reader 4c36eec3, the Divine Order layer from b65b7f79, advisors 9e02f5c7 and Oleander commands 04bb3641. The original Quince study is retained for the dialogue comparison. Its extra 54 master clocks on 5F4 were removed before integration. The new probe checks all 114 addresses of that event at four depths and all cursors in 4D. The 4D layer occupies 3,836 script bytes, including terminators. The earlier 510 selector has changed once, so the 26 Pidona and 11 Loanne records add 36 new IDs and 17 more scripts.

Oleander ran from about 00:07 to 00:26 EST alongside Primrose and this batch. The reader work began around 00:14. The first combined pilot started around 00:25. It passed the 54,350-frame square battle comparison and the 32,830-frame workshop route. The save matrix ran from about 00:27 to 00:31 while the remaining story and menu branches were recorded. The first staging check caught a control recording being refreshed with an extra screenshot. After it finished, all 28 Pidona and 35 government visits passed. Staging finished at 00:34. The 28 combined and parent tests passed in 93.7 seconds. Seven additional Pidona tests passed. A link audit found a broken method link in the nested battle gallery. The generator now computes its relative path and the new test checks all 50 links in that gallery. There were no owner waits. Do not add overlapping intervals when comparing throughput.

The [next policy trial](work/hibiscus/policy/aligned/index.html) is separate. tools.redbud.council() applies a6160d53 to Rosehip and yields 0f4889c5. Its combined 869 markers passed the 74,184 Quince checks. Keep its 32 records out of the playable totals until that release passes. Leave private hardware validation deferred.

## 2026-12-26 — Primrose staged

[Combined trial](work/primrose/index.html) · [Safety and route evidence](work/primrose/verified.json) · [Coverage notes](docs/primrose.md)

Primrose remains available via tools.primrose.read(). The private ROM 2efd2de3 combines the workshop cc177ac2, Help 3c09240c and the Narcissus return fix a6e5a6df rebased on Lobelia. The IPS f7938808 reproduces it. Growth is 29 Steam workshop records across four scripts and three Help records across three scripts, plus 15 separate battle positions. The command comparison builds the two dialogue changes before adding the Defend layer.

Work on the workshop began around 23:55 EST while Lobelia was in testing. Combined verification began around 00:08. The 32,830-frame workshop and 54,350-frame Yarmouth recordings ran first. Both agreed exactly. The matrix and battle recordings followed once those paths passed. Staging finished around 00:13 with no owner waits. All 28 focused tests passed in 76.479 seconds. The original Help prototype inserted a second newline after an automatic wrap. It was already corrected in the combined candidate. Two lights returned one frame apart under maximum ratings. Keep the separate assisted and unassisted limits in the report.

## 2026-12-26 — Lobelia staged

[Playable comparison](work/lobelia/index.html) · [Check results](work/lobelia/verified.json) · [Polish decisions](docs/spacing-review.md) · [Regression study](work/lobelia/diagnosis/index.html)

Use tools.lobelia.read() for the next integration. The private cartridge e6a300de starts with Iris a3443179. Three batches added 42 distinct Steam records across four more scripts, reaching 710 and 241. Kalmia finished two already counted scripts. Hibiscus added 26 labels across four more. Keep three numeric format strings and Jasmine’s five battle commands separate. The patch f239c6d8 reproduces all 8 MiB from clean Japanese Rev 1.

Work overlapped Iris packaging from roughly 23:32 EST on December 25. First combination around 23:53. The early government dispatch changed the subsequent battle on f2a03e1d. A threshold check on 9ffdb831 changed an earlier B6C call and the replay missed the inn. Both kept their recorded failures. A test initially counted the 391 existing low-bank marks in the 705 new ones. The corrected test checks the low bank byte for byte and counts the upper bank separately. The 132-clock version passed the Yarmouth run around 00:00. All 54,350 frames match the reference, including the full memory hashes. The compatibility matrix finished at 00:04 and export around 00:05. No waits for the owner. Two compatibility runs on failed candidates were avoidable. Run the most sensitive controller path first on future combined images. These runs still differ too much in scope to claim a throughput increase.

The [second pilot](docs/lobelia.md) passed 12 boots, 3,072 selectors, 473,605 cursor tests, 12,288 extra edge cases, nine save writes, 27 reloads, 171 save screenshots and six imports. The 53 government cases are assisted. The Yarmouth route reaches a defeat. A victory remains open. Twenty-two component tests passed in 46.185 seconds. A separate 22-test integration, patch and reporting run passed in 79.678 seconds. The six main reports and notes passed 164 file and fragment link checks.

The separate [Narcissus replay](work/narcissus/lobelia/index.html) now passes on e6a300de. Use tools.narcissus.apply on Lobelia for a6e5a6df. Five pairs cover 15 positions and 16,854 frames. Pidona workshop and government Help are next. The workshop uses the Kalmia parent and 55:B900–DC37 including masks in the unused sections, a jump through 55:6070 and the first section of the bank 55 bitmap. Reserve 55:EA90–EEAF and 6C:A632–A6B5 for government Help on Lobelia. Compare every edit to the appropriate parent before combining. [Fatima’s earlier relocation](work/fatima/index.html) has a negative regression test. It changes a later battle and stays out.

## 2026-12-25 — Iris staged

[Private build](docs/iris-pilot.md) · [Final polish log](docs/spacing-review.md)

The user chose four pixels for Robin’s laugh, then delegated future spacing decisions to the team until final polish. Record comparisons there. The user deferred hardware checks to a later milestone. Iris a3443179 passed the targeted replay and nine edge captures, and its IPS reproduced the reviewed image. The initial safety matrix belongs to dfbed6e4. Preserve both sets of evidence and carry the four-byte adjustment forward when joining work based on the pilot.

## 2026-12-25 — Iris pilot

[Visual report](work/iris-pilot/index.html) · [Measurements and timings](docs/iris-pilot.md) · [Timed lettering](work/freesia/beats/index.html)

Three independent candidates applied without overlap in either order. The joined cartridge dfbed6e4 passed boot, save, event routing and all three focused checks. Added 67 records across 18 additional scripts in about 17 minutes through joined verification. Twenty-two regression tests passed in 66.182 seconds. The remaining laughter choice affects four bytes. Preserve the baseline image for comparisons. The separate 847 relocation drew the correct text on five name and speed cases, but the forest outcome changed. It has not been merged.

## 2026-12-25 — Private Azalea build and first combined pilot

[Build and save checks](docs/hardware-azalea.md) · [Battle comparison](work/azalea/paired/index.html) · [Dahlia repair](work/dahlia-fix/narrow/index.html)

The pilot began around 23:14 EST. The user selected Sorrel AB and four button pauses for Fatima. Both Sorrel choices were in Azalea. The approved standalone tavern scene conflicts with the Loanne allocation. It remains separate. The first attempted move into bank 42 loses the Naj Desert lettering and misreads the live name branch on tick 2667. Keep the failed recording for comparison.

The first Dahlia B image changed a Lobo fallback and delayed Thomas’s encounter. Keep its failed captures. The narrower selector restored the routes. The corrected candidate passed five focused tests in 10.385 seconds. Thomas’s entire recording matched, and the two panel changes affected 1,951 of 22,124 frames. Its separate Snes9x save and reload captured identical data and screens to Azalea. No new field scripts.

Azalea passed 12 cold starts, all 3,072 event selectors, 473,605 marker probes, nine save writes and 27 reloads. The new verifier compares source compiler output for all 54 changed event slots against the fresh Mesen traces. The first save check used a pre-Catalpa Funds reference for the new hash. After confirming that all 171 matrix screenshots matched Cumin, registered Azalea with the existing compact Funds and door checks. The original 4 MiB build is untouched. The new private ROM and IPS went into build/latest-build at about 23:22.

## 2026-12-25 — Workflow pilot prepared

[Batch procedure](docs/workflow.md) · [Progress and dialogue candidates](work/cumin/progress.html)

Start measuring active time and accepted work on resumption. The Azalea baseline is 601 distinct Steam records in 219 scripts, up 90 and 42 since Pepper. The first review group has 185 possible passages in 82 scripts fitting the smaller sample window. These remain unverified. The two provisional Sorrel layouts still block staging. The workflow update leaves the ROMs, IPS files and paused goal untouched.

## 2026-12-25 — Dahlia checkpoint

The user chose **B** in the [two-panel comparison](work/dahlia/widths.html). Keep the 60-pixel interior and 6 / 7 pixel margins on both panels. The work in tools/dahlia.py, tools/dahlia_run.py, tools/dahlia_review.py and tests/mesen/dahlia.lua is provisional. Azalea remains the last verified emulator trial.

Both widths completed Katarina’s cold boot and battle replay under work/dahlia/paired. Both Khalid recordings failed the Snes9x check for SRAM size or duplicate images. Diagnose the first difference from Azalea before promoting anything. Check the remaining Thomas, target menu and Mesen jobs from extra() for completed artifacts before resuming. Preserve the completed captures and use fresh folders for any retests. The selected trial’s SHA-256 starts with 304cf524. No change to the playable builds.

## 2026-12-25 — Azalea and the last attacker

[Both wins](work/azalea/paired/index.html) · [Name tests](work/azalea/paired/index.html#names) · [Technical notes](docs/azalea.md)

Followed Steam final_battle 1 through the FD:9B3C command and its nested name lookup. The battle window now reuses the Bold name renderer and ten progressive strips for “is way too strong...”. Redrawing every letter of the phrase missed a text wait. Replacing the first name tile at column 32 left four stale pixels beside typed Katarina. The final 288-byte transfer starts one tile earlier. Tests compare the entire first line in RAM and require default and retyped Katarina to produce identical screenshots.

The paired Azalea SHA-256 starts with 41f0348c. Katarina and Khalid both show the message for 138 frames and reach their earlier outcomes. Katarina’s work RAM rejoins Orchid at 29,910. Khalid’s party and RNG traces agree with Orchid, with differences in internal snapshot state. The remaining enemy panels still use different drawing routines. Keep the private builds unchanged while the two provisional Sorrel layouts await review.

For the next panel experiment, Nutmeg’s old lower reader guard correctly rejects Azalea. Clove replaced FF:ECC0 with a jump to 5E:B300. Preserve this dispatch and retest existing attack labels. In Katarina’s winning trace, FD:0B78 first appears at 22,023 with origin 0105. The lower reader uses 1307 and actor 1597 at 23,075. The target width word varies with the preceding command menu, so it cannot identify the target panel alone.

## 2026-12-25 — Orchid and the two spoken attacks

[Comparison](work/orchid/final/index.html) · [Technical notes](docs/orchid.md) · [Overall report](work/cumin/progress.html)

Extended Dill’s reader for Snake Shot and Artful Slash on the Peony cartridge. The new branches require the source, actor, origin, width, bank and caller observed on Katarina’s route. The first delay settings changed the random cursor and party data. Discarded that version. The revised Mesen probes agree on both return clocks and the earlier three cases.

The winning Snes9x runs agree on the complete input and party traces. A separate checkpoint replay checks all 8,449 images and pins the work RAM stream through the return to field dialogue. Seven Snake Shot bubbles and five Artful Slash bubbles account for all 389 changed images. Khalid’s campaign and the Pidona route also match Peony. Orchid remains an emulator trial. The Evil Ogre uses separate name panels and a blue dialogue window at 29,715.

## 2026-12-25 — Peony and Mikhail’s third-position commands

[Two command lists](work/peony/final/index.html) · [Remaining battle text](work/peony/final/index.html#remaining) · [Technical notes](docs/peony.md)

The escape route uses 155B for Mikhail and 154C for Khalid. The old list at 68:8800 accepted Estoc and Snake Shot for 154C only. The 15-entry table at 68:9900 keeps every existing row and adds the two 155B placements. Reuse both Fennel masks. Keep Snake Shot’s two entries last to fit the one-byte starting offsets. The new waits are 1,646 and 1,409. The 29 Mesen pairs preserve the original 13 commands’ return clocks. Both new command returns are on the original frames and scanlines. The alternate bank tests stop at C2:3813 before the postprocessor.

Katarina’s winning replay matches the Lotus inputs through 30,977. Seven menu appearances change 346 of the 8,449 battle images. Five additional recordings cover cancellation, cursor movement and switching panels. The sliding test follows the on-screen ink and the locations of changed pixels in 32-pixel steps. Khalid’s 76,480-frame run has 55 changed stack samples at 1F5E. All 11,137 sampled pictures match. The Pidona controller replay has identical memory hashes through 34,700. Peony stays private with the other emulator trials.

For the next spoken titles, the first visible examples in work/peony/final/win/trial/screens.z are at 22,624 and 22,860. The frame numbers in boss.tsv use the tape index. The matching power-on state at victory/s21790.bin has digest 1f48824358b6696909e407c9c0597f2a23888e4d9488216dcaa5d08668fc8052. Use tools.peony_run.tape('win') through the battle and tools.lotus_run.victory()[0] through B59. The separate target, lower attacker and enemy speech examples are at 22,435, 23,100 and 29,715.

## 2026-12-25 — Lotus and Katarina’s escape to the throne room

[The two windows](work/lotus-meeting/final/index.html) · [Name comparisons](work/lotus-meeting/final/index.html#live) · [Victory run](work/lotus-meeting/final/index.html#throne) · [Reproduction](docs/lotus.md)

Event 414 occupies 53:9018–922B. The selector changes once and the Dill bitmap adds 81 markers. The event uses the existing variable reader for typed names and four new mask entries for the original member, Khalid, Baron and Godwin. The first layout scrolled the title away after filling the last cell. The final reflow fits 126, 122 and 127 pixels. Six native skips after the greeting and one after the last line preserve the movement and party timing.

Seven paired Snes9x recordings verify both windows and the wait after B3C. The final line remains until A even with a ten-second delay. The usual Pidona walk still reaches the inn on the Lilac schedule. The separate 30,977-frame victory recording starts at power-on. Use the input in tools/lotus_run.py to reproduce the escape, fight and B59 without changing state. All 8,449 combat images and bank 7F digests match. The replay confirms 24 transient differences of one to four bytes in 7E:2000–AFFF during video refresh. Their effect remains unresolved. Party data, RNG cursor, victory frame and later speech all agree.

The next command case is Mikhail at frame 22,416. The live command order here is Katarina, Khalid, Mikhail. The player has left Katarina’s gear hidden. Fennel’s Estoc and Snake Shot entries match a different panel on Khalid’s route. The control and trial checkpoints at 21,790 in work/lotus-meeting/final/victory are immediately before combat.

## 2026-12-25 — Lilac and the dungeon key

[Four Steam lines](work/lilac-key/final/index.html) · [Rescue or escape](work/lilac-key/final/index.html#escape) · [Test notes](docs/lilac.md)

The four events 40E–411 occupy 53B120–53B315 with 87 new markers. Approach the southwest stairs from the right at Y 568. The key is on the table on map 257. Check both occupied cells, then the empty one twice. On the standard walk F4BD changes from 00 to 08 at 10,721 and to 09 at 12,063. Both builds preserve these frames. The first pause in 40E starts five frames later, the occupied and repeat messages seven later. The four power-on pairs cover 72,964 frames per build. Fourteen more pairs vary individual reading times.

After the arrest, 412 takes the hidden-key route to 413 without changing any flags by hand. The escape leads to map 04E and then 04C. Event 414 begins on frame 18,623. The new recording in work/lilac-key/final/meeting/trial has a checkpoint three frames earlier. Keep the 414 meeting out of the English total until its own verification.

On the older rescue tape, Tatyana arrived 369 frames later and the recording missed the ferry. The 410 slot check in tools/fennel_input.py moves the four-tick A press to 12,288 on the same completed speech. With those inputs the 34,700-frame Pidona route agrees on event, position and party throughout. Full memory agrees from frame 14,069. Both recordings are retained. The verified playable files remain unchanged while the two Sorrel layouts are pending.

## 2026-12-25 — Iris and the five names in B59

[Victory speech](work/iris-rescue/final/index.html) · [Edited names](work/iris-rescue/final/index.html#live) · [Test notes](docs/iris.md)

The regular name lookup uses D51D. On Katarina’s rescue route, B59 is inside 412 and the active return is D522. The B63 comparison now passes a miss to the nested B59 reader. The five names reuse the direct route’s masks. Removing the duplicate Sarah call advances the final hold by four frames and preserves all five 36-frame holds.

An early version missed the ferry with the established input. Keeping B63’s success path intact and using absolute addressing for the two name-end loads restored the full 34,700-frame Pidona walk. Across the three routes, 18 captures match the approved foreground. On the left cabinet walk Tatyana arrives 362 frames later. The event sequence, final position and party agree. Khalid’s direct route and nine assisted edited-name replays match Poppy.

## 2026-12-25 — Poppy and Katarina’s equipment

[Menus and storage](work/poppy-gear/final/index.html) · [Rescue comparison](work/poppy-gear/final/index.html#rescue) · [Test notes](docs/poppy.md)

Five scripts use 53AD00–53AE2D and 53AE48–53B02C with 126 markers. The wide window keeps the 151-pixel Steam prompt visible above the choices. The smaller retrieval window still fits. All 118 English captures, 26 visits and 36 single-frame input comparisons passed. Four Clover replays matched again. The 57 regression tests passed.

The two longer walks confirm the native item transfer on rescue. On the right cabinet walk, Tatyana arrives later and the player speaks to a local first. Final inventory and party data agree. Both builds show Japanese inside the translated B59 speech on this route. Check the second saved return at D522. The direct route reads D51D.

## 2026-12-25 — Clover and Katarina’s palace walks

[Explore Loanne](work/clover-palace/paired/index.html) · [Test notes](docs/clover.md) · [Progress](work/cumin/progress.html)

Steam records 62420, 63087, 63094 and 63099 cover 402 and 415–417. The four scripts use 53AC38–53ACF6 and add 38 markers. The emulator trial reaches 580 Steam entries in 209 scripts. Four walks from power-on cover 43,997 frames per side. Three guards use 415 on maps 256, 255 and 25B. The two extra shouts were tested by replacing the corridor guard’s dialogue number. The twelve checkpoint pairs cover 11,666 frames per side. All 13 earlier Mallow recordings matched again.

To reach Katarina’s throne scene, go around the northeast staircase from the right and descend to 255. Turn west to the double doors into 258. Event 908 selects 909 with the actual story bytes 00 FC. Her step back begins at 10,268 on both builds. Entering 25B from two sides also reaches the equipment interactions in 403 and 409. Keep the playable files unchanged pending the Sorrel layouts.

## 2026-12-25 — Mallow and three throne branches

[Compare the visits](work/mallow-throne/final/index.html) · [Test notes](docs/mallow.md) · [Progress](work/cumin/progress.html)

Steam 53587, 53601, 53624 and 53626 bring the trial to 576 records in 205 scripts. Mallow uses 53AA00–53AC30 for scripts 909–90B. The new reader at 6AC300 handles variable text in 53AA00–53B35F using Salsify’s bitmap. A blank advance after the final visible pixel could consume a ninth tile for eight W’s. The encoder now checks the actual ink before omitting that empty tile. The default and typed Mikhail images match.

The 13 assisted pairs cover 6,729 frames per build. The default step back starts at 136,351. With a substituted leader the step varies by up to four frames from Salsify, with the same final position and return. Monika’s three pauses accept all three button schedules. Work opens the original government menu, while rest and B return to play. Replaying both power-on visits, the eight voices and 19 pub visits reproduced the earlier recordings. The playable files remain unchanged.

## 2026-12-25 — Salsify and the throne

[Julian’s visit](work/salsify-throne/paired/index.html) · [Eight speaker settings](work/salsify-throne/paired/index.html#voices) · [Test notes](docs/salsify.md)

Steam 53547 and 53553 now supply the ordinary throne visit. Both routes from power-on ran for a combined 273,954 frames per build. The four English replies are ready within two frames of the Japanese response. Julian sits and stands on the same frames. The three assisted redirects lead to the original first screens in 909, 90A and the 90B work menu. Follow the speaker setting at F4BE for the shared reply and the separate conditions at F484–F485 for the redirects.

The ordinary text bitmap at 5D1100 is copied to 6AC000 and extended to cover the gap before 53B360. The 3,072 event selections and 229,379 marker results change only at 908 and its 36 text blocks. Nineteen earlier pub pairs reproduced the original captures and logs. Direct imports of the ROM assembly helper avoid exceeding Python’s import recursion depth when running the latest tests first. All 44 tests across twelve modules passed. The [overall report](work/cumin/progress.html) now shows 572 entries across 202 scripts.

The [additional branch probe](work/salsify-throne/next/probe.py) uses the earlier frame 136,300 checkpoint. With the same assisted flags, 909 needs one A press and returns at 136,527. The prayer in 90A uses three advances, including a [middle page](work/salsify-throne/next/b/t136714.png) and a [closing page](work/salsify-throne/next/c/t136887.png). It returns at 136,893. Preserve the original three advances while wrapping Steam 53601. In 90B the [first choice](work/salsify-throne/next/work/t136704.png) opens the government menu at 910. The [second choice](work/salsify-throne/next/rest/t136704.png) returns to play at 136,530. The 90B choice bytecode lives in the caller while the active event ID remains 956 during the choice. These are untranslated checks on Salsify. No natural entry is claimed.

## 2026-12-25 — Cress and the kitchen staff

[Both walks](work/cress-kitchen/balanced/index.html) · [Default and typed names](work/cress-kitchen/balanced/index.html#names) · [Test notes](docs/cress.md)

The cook’s 39 00 refers to the first member. Steam 52347 moves the name to the closing line. The new FF token handles all eight default spellings and keyboard entries. The first draft shifted the stack traces for earlier edited names. Matching the original memory accesses and internal cycle restored all 29 older recordings, including every saved memory snapshot. Both controller routes and the 64 added checkpoint pairs passed. The kitchen adds 52347 and 52419 in 448 and 44D. The combined kitchen suite passed 40 tests.

## 2026-12-25 — Borage and the two guards

[Power-on visits](work/borage-guards/paired/index.html) · [Names](work/borage-guards/paired/index.html#names) · [Test notes](docs/borage.md)

Events 44B and 44C each use one Steam record. The four routes agree with Chicory over 543,830 frames per build. The second acceptance needs a 300-frame wait before the walk to reach both moving guards at the same positions. The 13 name pairs include separate substitutions for Julian and Monika. The only typed versus default difference is the advance arrow’s blink. All 36 tests across ten modules passed. The [overall report](work/cumin/progress.html) now counts 568 Steam entries across 199 scripts.

The next three conversations can be reached from the frame 135,253 checkpoint after the first acceptance. The controller traces under work/borage-guards use `d30 w120 d50 w120` to leave room 051. For the kitchen add `l100 d150 r62 u40 w150`, then `u18 l24 u60 w125 d3 w12 a3 w160` for 448 or `r85 u57 w15 a3 w180` for 44D. For the throne use `l210 w90 d16 r32 u50 w160 u240 w60 a3 w160` after leaving room 051. The automatic story tracker missed the leader token in 448. Check its 39 00 bytes directly against Steam 52347.

## 2026-12-25 — Chicory and the Princess Guard

[Three decisions](work/chicory-palace/paired/index.html#choices) · [Name comparisons](work/chicory-palace/paired/index.html#names) · [Test notes](docs/chicory.md) · [Overall progress](work/cumin/progress.html)

Chicory adds 13 Steam entries across nine scripts. Julian’s three power-on pairs covered 405,759 frames per build. One extra A press preserves the recommendation pause from Steam. All three outcomes return control at the same frames as Savory. The additional 16 checkpoint pairs cover 134,992 frames per build. They include a low-word carry in Mikhail’s treasury and a nested script return. Only the inactive cursor’s bank differs at the nested exit. All 19 final screens match.

The checker now derives the native bank for selector comparisons and verifies all 186 additional text markers. The tests passed across 32 cases in nine modules. The next two guards in room 051 use 44B and 44C on Julian’s first acceptance route. The Borage comparison below the palace interview in the plan includes both Japanese captures.

## 2026-12-25 — Savory and Sarah’s request

[Ellen’s decision](work/savory-loanne/paired/index.html) · [Tests and placement](docs/savory.md)

Ellen’s two answers at Thomas’s table lead to the original party changes on both power-on routes. Removing the duplicate menu command restored the original input sequence. All five timed holds still last 18 frames. The comparison covers 464,143 frames per build and 18 additional checkpoint pairs. The trial adds 20 text records across three scripts. Two further Steam records contain only spaces. The [progress report](work/cumin/progress.html) now shows 553 entries in 188 scripts. The Lovage notes now identify the recorded name as Luna.

Julian’s next palace controls start from frame 133,047. [Accepting immediately](work/chicory-palace/yes/t135253.png) and [accepting after Monika asks](work/chicory-palace/later/t135253.png) lead to map 051 through B5B. [Refusing twice](work/chicory-palace/no/t135253.png) leads to map 04B. These are pre-translation checkpoint recordings on Savory.

## 2026-12-25 — Lovage and Ellen’s second visit

[Both visits](work/lovage/paired/index.html) · [Route, motion and checks](docs/lovage.md)

Ellen first meets Khalid before seeing Julian. After talking with Julian, Thomas and Sarah she returns and Khalid joins. The unassisted recordings agree over 234,527 frames per cartridge. Moving the original movement commands around two English blocks and two native skips fixed a one-frame stall. Both versions reach the same destination in four frames. The new English passage uses two more advances. The trial adds seven Steam records in two scripts for a total of 533 in 185. The [overall report](work/cumin/progress.html) distinguishes this trial from Chervil and the eight-opening audit.

## 2026-12-25 — Sumac pub invitations

[Comparison](work/sumac/final/index.html) · [Implementation and checks](docs/sumac.md)

Thomas and Khalid now ask Julian to join them in English. Their menus, travel instructions and farewells add 15 Steam records across six scripts. Both power-on routes match Pepper over 276,602 frames per cartridge. Another 73 assisted pairs caught a leftover Japanese line on Ellen’s path. Splitting the ship directions across three rows cleared it without changing the wording or the neighboring window. The trial totals 526 entries across 183 scripts.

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
