# Translation workflow

Follow the [approved phase order](../PLAN.md#approved-work-order). Read the current handoff at the top of [DEVELOPMENT.md](../DEVELOPMENT.md). Start with one verified private image and work on one phase at a time. After the Phase 6 discussion the owner authorized [Phase 7A](phase7a.md) and the [7A.2 Japanese resource search](phase7a2.md). Keep later stages separate.

## Work within a phase

1. Inventory what the player sees, what already works and what is missing. Track completed items, remaining implementation, exceptions and deferred polish separately. Keep a separate record of what has been tested through normal play.
2. Use a single primary agent at High effort by default. Consider a specialist only for substantial independent work in the same phase when authorized. Reuse existing compilers, fixtures, checks and report templates. Keep new outputs separate from prior work and check ownership before writing.
3. Group work by shared data format, renderer or screen. For Phase 5, aim for 100–300 records when compatible. Check Japanese boundaries, speakers, control codes and actual window sizes. Separate ambiguous matches for individual review. Resolve them before closing the phase.
4. Preserve Steam wording and punctuation for shared content, the approved Bold font, live names, game mechanics and save compatibility. Reflow or paginate as needed. Correct only spelling and small, clear mistakes. Record both readings and the reason in the editing log. Translate SFC-only text directly into natural English using Steam names and terms. Log it in [the editing list](editorial.md). Log wording concerns for [editing](editorial.md). Use settled preferences for routine spacing and record new comparisons in the [polish log](spacing-review.md). Ask about major visual or editorial decisions, gameplay changes, material departures from Steam, effort changes, destructive actions or external release. Keep all files private.
5. Publish at meaningful checkpoints. Use one consolidated HTML report with representative before/after captures, exceptions, test scope and the remaining inventory. Update the plan and development log. Refresh the private ROM and IPS in `build/latest-build` only after the relevant checks pass. Retain the last verified pair and the owner’s saves.

## Select checks by risk

| Scope | Checks |
| --- | --- |
| Every changed record and build | Check source matches, encoding, controls and substitutions, pixel bounds, references, protected bytes, allocations and collisions. Verify the target hash and IPS round trip against the original Japanese v1.1 image. |
| Menus, battles and minigames | Use focused Mesen captures. Reuse Lua, checkpoints or test-only memory fixtures for representative states, edge values, redraws and changed controls. Label assisted coverage. Keep all fixture changes out of the playable ROM. |
| Ordinary story text | Verify every record offline. Sample each layout and inspect exceptions in the emulator. Reuse nearby checkpoints. A natural controller route for every conversation is unnecessary. |
| Shared code, mapping, save or timing changes | Exercise affected callers, state and input boundaries. Use the relevant earlier routes and save checks. Expand coverage for unexplained differences. Use existing Snes9x automation where useful and additional cores for actual compatibility questions. |
| Phase checkpoint | Review the inventory and run the relevant broader checks once. Record omissions explicitly. Keep unrelated long replays, full gameplay validation and the full multi-emulator suite out of routine releases. |
| Phase 7 after discussion | Use the [regression archive](regression.md) for the agreed final matrix, clean rebuild, playthroughs, proofreading, missing text audit and hardware work. |

Hold affected work on wrong text, clipping, corruption, lost input, changed outcomes or unexplained failures. Add focused regression cases. Preserve the earlier [Lobelia failures](../work/lobelia/diagnosis/index.html) as examples of shared reader changes that warrant checking other callers.

## Recording storage

Check actual free space with `df -h .` before a large recording and at phase checkpoints. Finder and `du` can count shared APFS blocks more than once. Keep full routes and per-frame video out of routine checks. Prefer one checkpoint, a narrow state sample and selected screenshots. Reuse prior recordings. Preserve the source, saves, build pairs, reports and regression evidence.

The [Mesen capture helper](../tools/spell_menu.py) now calls [trace compression](../tools/trace_space.py) after the emulator exits. This handles closed bin, tsv and log files of at least 256 KiB inside work. On macOS it verifies the compressed copy byte for byte and checks the original is unchanged before replacing its storage. Unsupported compression keeps the original. For a separate completed recording, run `python3 -B -m tools.trace_space <folder-relative-to-work> --minimum-mib 1` to inspect candidates and add `--apply` to compact them.

For large historical archives, [APFS sharing](../tools/replay_storage.py) compares z streams and generated test.sfc files under work. Run `python3 -B -m tools.replay_storage` for a comparison or add `--apply` to share exact matches. Each path keeps an independent file. The command reports logical bytes, which can already share space. Prefer `replay_storage.share` with a specific reference for new large streams. Skip another archive-wide pass unless a new storage issue warrants it.

## Measure the next checkpoint

Record goal token and time counters at the beginning and end, accepted work, failures, rework and test scope. Compare similar work using verified screens or checks completed for infrastructure and UI, and distinct accepted records per million goal tokens for dialogue. Count overlapping time once. Goal token counts do not reveal the share of a weekly subscription used.

## Offline checkpoint

Run `python3 -B -m tools.checkpoint` to verify the Chamomile baseline without a gameplay replay. Use `python3 -B -m tools.cartridge_audit` to regenerate the [baseline report](../work/phase1/index.html) and range inventory. Run `python3 -B -m unittest tests.test_checkpoint` for positive and negative examples.

For subsequent features use the [shared functions](../tools/checkpoint.py) from the feature compiler.

1. Confirm the caller, source ID, window size and original ROM bytes. Use `text_rows` for plain Steam labels and `field_pages` for matched plain dialogue. Keep live substitutions and special control paths in their dedicated encoders.
2. Combine guarded writes as triples of file offset, expected bytes and same-length replacement. Use `compose` with the verified parent and hash. Use `verify` with the independently produced candidate and expected digest to check the entire byte scope, headers, Bold data and IPS round trip.
3. For field allocation use the [survey](../tools/cartridge_audit.py) on the current parent. Ranges use file offsets and exclusive upper bounds. Recheck references, reservations, separators and bitmap ownership. The map covers field storage only.
4. Use `report` for one gallery with measured results and representative paired images. After focused checks pass, `expanded_patch.export(source, image, digest, name)` writes the verified private pair without overwriting different files. Keep the original long-run stage modules for historical reproduction.

## Existing story report commands

The report derives its counts from the Cumin opening ledger and the accepted field batches registered in [the report generator](../tools/cumin_progress.py). Register new field IDs and script sets only after validating the parent, result and captures. Keep historical checkpoints fixed. Refresh the controller count only from a new opening audit. The overall effort estimate is a planning judgment.

For a quick offline dialogue check, run the first command plus the tests for the changed feature. The second command refreshes the report from retained evidence. The third verifies the report and opening ledger.

```sh
python3 -B -m unittest tests.test_field_progress tests.test_batch tests.test_event_rebuild
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_cumin_progress
```
