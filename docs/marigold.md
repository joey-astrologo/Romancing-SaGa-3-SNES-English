# Marigold · held trials

[See the army and speech comparisons](../work/marigold/index.html)

These images are diagnostic controls. Neither belongs in the private build folder. Do not add their government records to the progress report.

## Outpost

The [government warnings](../work/hibiscus/threats/paired/index.html) cover 19 active Steam records in 915, 959 and 95B–95E. Their immediate checks passed 21 assisted visits and 11 button probes. Earlier visits exposed a different problem. The game checks 95E and 959 on the way to the throne even when it displays neither warning. Relocating those checks changed five observed script addresses. A change at 7E:0361–0362 during the outpost fight warranted a longer replay.

The comparison starts at the prepared throne checkpoint on frame 136,300. After accepting the invitation it presses A for three frames every 43 frames starting at 138,600. This is a sensitivity test with fixed inputs. The first change to the party and clock region occurs at 139,830. The trial returns to 962 at 142,045. Verbena returns at 142,578. The separate government-only image d6152df1 and the combined 363577c1 trial produce identical traces through 151,999. Sundew and Verbena likewise match each other, including every work RAM hash, all ten screens and each recorded RAM sample.

[Outpost test](../tools/marigold_council.py) · [Reference](../work/marigold/play/old/t140713.png) · [Held](../work/marigold/play/new/t140713.png) · [Restored](../work/sundew/3c8607d7/outpost/t140713.png)

## Speech

[Three spoken moves](../work/marigold/4d5f1b84/battle-report/index.html) pass a local test of all 416 changed frames across 13 casts. The 4d5f1b84 image changes working memory during three unrelated palace replays. The differences persist for 863, 356 and 460 frames respectively. The two other routes and all captured pictures still match. Preserve this case in the [regression tests](../tests/test_marigold.py) while narrowing the new calls.

The separate upper Lightspeed title and both groups of Pidona dialogue are covered by [Sundew](sundew.md). The 19 crisis messages, completion notices and three shouted moves need independent approval through the regression suite.
