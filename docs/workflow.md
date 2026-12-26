# Translation workflow

Use this procedure when the translation goal is active. The [development log](../DEVELOPMENT.md) identifies the current verified parent, unfinished tests and user decisions. The [progress report](../work/cumin/progress.html) separates that parent from the playable build.

## Work in batches

1. Start from one verified ROM hash. Reserve the scripts, ROM ranges, shared files and a fresh output folder for each task before writing. Reuse existing routes and checkpoints when their inputs and state are compatible. Keep original recordings intact.
2. Prioritize story coverage. Review [candidate groups](../work/cumin/progress.html#next) by location, caller and common window. Aim for dozens of records together when they share a proven layout. Check Japanese boundaries, event logic, speaker, control codes and real window dimensions. Split uncertain branches into a follow-up list so ordinary dialogue can proceed.
3. Use Steam verbatim by default. Reflow and paginate with the existing Bold renderer. Reuse layout and replay tools across scenes. Log wording concerns for [later editing](editorial.md). Attach evidence for exceptions.
4. When parallel work is available and authorized, divide independent tasks among dialogue, menus and descriptions, and battle graphics. One lead owns the shared allocator, combined image, report and build promotion. Each contributor returns parent hash, edits, distinct record and script IDs, test results, captures and unresolved risks. Recheck overlaps and affected scenes on the combined image.
5. Keep one visual report per batch with representative before/after captures and all exceptions. Apply settled preferences. For new spacing and VWF choices use the recommended treatment, keep labeled comparisons and measurements in the [final polish log](spacing-review.md) and defer owner approval to polish. Continue without spacing prompts. Ask before departing from Steam, changing gameplay or model effort, destructive operations or external release. Continue unrelated work while awaiting a decision. Track harmless polish separately. Hold affected work on wrong text, clipping, corruption, lost input, changed outcomes or unexplained failures.

## Test according to exposure

| When | Evidence to collect |
| --- | --- |
| Each edit | Run relevant offline tests for source matches, encoding, actual layout bounds, protected bytes, pointers, allocation and round trips. Add a regression for each bug. |
| Each related batch | Exercise changed branches and the return to play. Use saved Snes9x automation where available and Mesen for focused traces, rendering and timing. Compare screenshots, choices and resulting state. Check substitutions, delays and boundary input where relevant. |
| Combined checkpoint | Pilot a broader integration run after three accepted batches or sooner for changes to shared rendering, timing, event logic, memory mapping, bank allocation or saves. Repeat affected cold boots, routes, menus, battles and save/reload checks. Bring forward other cores immediately for compatibility risks or inconsistent results. |
| Release candidate | Rebuild from pristine inputs and run the [full matrix](regression.md) without skips, including Mesen, Snes9x, bsnes and bsnes 2014 Accuracy. Record versions and hashes. Retain the FXPak Pro playthrough and route checks in the [project plan](../PLAN.md). |

A test failure stays open until reproduced or explained against the parent. Keep assisted visits separate from controller routes. Preserve the last working playable files until staging checks pass.

For shared text readers, replay a route with existing callers before spending time on the combined save matrix. The [Lobelia comparison](../work/lobelia/diagnosis/index.html) shows why. Both rejected candidates passed local menu tests. One changed an earlier palace lookup. The other changed the fight after entering and leaving the inn. Keep those cases in the regression suite.

## Measure the first three batches

Record the start and end of active work, waits, time spent testing, net new distinct records and scripts, UI or battle results, failures and rework in the development log. Count overlapping work once. Compare accepted dialogue per active hour across comparable tasks and check for regressions. Revisit the cadence after the pilot. There is no measured speedup yet.

The report derives its counts from the Cumin opening ledger and the accepted field batches registered in [the report generator](../tools/cumin_progress.py). Register new field IDs and script sets only after validating the parent, result and captures. Keep historical checkpoints fixed. Refresh the controller count only from a new opening audit. The overall effort estimate is a planning judgment.

For a quick offline dialogue check, run the first command plus the tests for the changed feature. The second command refreshes the report from retained evidence. The third verifies the report and opening ledger.

```sh
python3 -B -m unittest tests.test_field_progress tests.test_batch tests.test_event_rebuild
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_cumin_progress
```
