# Heather · Loanne Palace

[Comparison](../work/heather/index.html) · [All visits](../work/hibiscus/shadow/final/index.html) · [Checks](../work/heather/verified.json) · [Branch details](hibiscus.md)

Heather keeps the bedroom portion of the [Bluebell study](bluebell.md). Its image is also the control used in that experiment. The original Japanese game, remaster sources and private checkpoints are required for verification. No battle changes from Bluebell are included.

Both doors keep their FB entries. Inactive conditions still run in the original engine. Three direct selectors in 4D handle Shadow and the reports. The 242 new marks bring the 4D total to 4,846. A guarded dispatch after the government handler uses 6B:0A30 with its own fallback at 6B:0A87.

Julian’s two ordinary visits use the controller alone. Enabling Mikhail’s permissions tests the visible branches. Rest takes six extra frames to draw. Each cartridge accepts a tap after the same three-frame interval from completion. The held-button delay is also unchanged. Calling Shadow needs one extra press. All twelve paired visits end on matching frames. The final Ryblov order waits for a button, followed by the original timer. Shadow’s reply fits on the middle row of the 9 × 3 template. The discarded one-row template had lost the start of the sentence.

The control set includes 4,713 dispatch tests, all 91 earlier government visits, the outpost, ten palace comparisons, twelve workshop cases, Thomas’s kitchen, nine save writes and 27 reloads. The earlier palace replay agrees throughout. The field count increases by 14 records in five scripts.

```sh
python3 -B -m tools.heather_stage
python3 -B -m tools.heather_report
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_heather tests.test_hibiscus_shadow tests.test_cumin_progress
```
