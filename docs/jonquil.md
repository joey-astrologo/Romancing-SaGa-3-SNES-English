# Jonquil · Loanne and Yarmouth

[Private comparison](../work/jonquil/index.html) · [Verification results](../work/jonquil/verified.json) · [Earlier failures](marigold.md) · [Final polish](spacing-review.md)

## Loanne

[Five warnings and the tax refusal](../work/hibiscus/gates/index.html) add 19 active Steam records. [Workshop deliveries](../work/hibiscus/gates/products/index.html) add two. The 43 distinct completion labels reuse item names. Normal visits, assisted flags and deliberate invalid orders are separated in the [government notes](hibiscus.md). The forced lottery outcome lets us test both decisions without changing the lottery code.

The original code now checks whether a message is due before accessing the translated text. Seven scripts retain their FC entry and transfer only at an active message. The tax refusal 915 has its own translated entry. The tests require exactly one changed selector out of 3,072 and cover 3,667 dispatch cases. The 631 new glyph positions bring the total in bank 4D to 4,307. The complete outpost fight now agrees with Verbena through the return to the palace. All 53 earlier development visits also retain their original traces and pictures.

The trial covers 32 crisis and tax cases and 59 completion and timing cases. Four decision menus open on the previous frame schedule. Steam gives the bandit warning a second manual page. The tax refusal takes ten more frames to draw. Completion notices require 3–29 extra frames before the pause depending on the product. Both sides accept the measured tap two frames after their pause starts. The warehouse receives two items and the same progress flags are set.

Two exceptional orders supplied directly in memory display Faerie Stone and Depetrifier. Their normal reachability and the earlier unassigned proposal fallback remain open. Two deliberately invalid item IDs still use the native Japanese name substitution.

## Robin

[All thirteen casts](../work/jonquil/9853717c/speech/index.html) cover seven Feints, four Piercing Lightnings and two Screwdrivers. Each bubble lasts 32 frames. All 416 changed pictures match the expected letter masks. Across the three earlier palace failures, 27 paired checkpoints now agree on the processor state and all 128 KiB of working memory. All six older speech calls and 18 additional checks retain the original return time. Six synthetic rejections move one scanline within the same frame. [Technical details](sundew-robin.md) include the controls and the protected battle code.

## Reproduction

The private files and original v1.1 source are required. These checks compare both construction orders, the separate trial recordings, the earlier government and palace controls, and the save matrix. They apply the IPS to the source and require an exact match to the staged ROM. The build remains partial. Hardware validation is deferred.

```sh
python3 -B -m tools.jonquil_stage
python3 -B -m tools.jonquil_report
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_jonquil tests.test_hibiscus_gates tests.test_sundew_robin tests.test_native_dispatch tests.test_cumin_progress
```
