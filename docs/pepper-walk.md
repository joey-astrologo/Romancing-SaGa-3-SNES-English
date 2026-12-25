# Julian visits Sarah and Ellen from power-on

[Paired gallery](../work/pepper-walk/paired/index.html) · [Measurements](../work/pepper-walk/paired/results.json) · [Pepper](pepper.md) · [Carob](carob.md)

Julian declines Mikhail’s offer and Monika’s follow-up. He walks to the Loanne pub with no companion in slot two. One recording recruits Sarah and the other recruits Ellen. Both conversations use Julian’s undecided reply, event 493. Neither 490 nor 492 is selected. The job offer and the two refusals are still Japanese.

| Route | Frames per build | Talk | Extra advance | Control returns | Second party slot | Departure flags |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Sarah | 136,880 | 136,040 | 136,340 | 136,662 | 02 | C1 A1 10 |
| Ellen | 137,802 | 135,912 | 137,262 | 137,584 | 01 | CA 11 10 |

All four final recordings start Snes9x with fresh SRAM, Julian’s default name and no checkpoint. Rough route discovery used separate emulator checkpoints. The input generator reproduces Julian’s 25,300 earlier forest samples. It reuses intervals from Thomas’s controller recording for the common paths, along with movement, waits and confirm presses for Julian’s own fights. The three-frame advance on Pepper lets the player read the undecided reply. The other buttons match Mint exactly.

Both pairs match every logged field sample up to the interaction. The remaining samples agree on event, map, position, activity, random cursor, time and party data, including the recruit and quest flags. The dialogue cursor and working memory differ during rendering. Each final picture differs at the same 62 animated background pixels after accounting for the camera offset. Sarah speaks from the lower window on this route. The 23 visible English windows pass the Bold pixel checks at their actual positions.

This evidence extends the tested routes without adding translated records or changing Cumin’s eight-opening ledger. The selected first answer to Ellen leads to event 479. The alternate 47A remains covered by the earlier assisted tests.

Run `python3 -B -m unittest tests.test_pepper_walk` to verify the evidence. Use `python3 -B -m tools.pepper_walk_check` to rebuild the gallery. To record again, pass an empty destination to `tools.pepper_walk.record`. The checker reads the paired directory.

## Thomas and Khalid

[Two more controller recordings](../work/pepper-walk/orders/index.html) · [Event sequences](../work/pepper-walk/orders/results.json)

The 138,297-frame Thomas-first recording reaches 466 and 467, recruits Thomas and talks to Khalid. Event 471 selects 490. Julian says he will go to Pidona with Tom. The 138,305-frame reverse order reaches 46F and 470, recruits Khalid and talks to Thomas. Event 468 selects 492. Julian says he will head north with Khalid. The first recruit stays in slot two in both cases. These are separate Pepper runs with no Mint comparison yet. Both match the first 135,851 field samples from Julian’s journey.

In both recordings Julian speaks. The Khalid and Thomas variants of the shared replies still have assisted coverage only. Keep the recorded cartridge as the control for translating the invitations and farewells. The runs also save emulator states for local checks at both conversations. Neither power-on route reads a checkpoint.

Use `tools.pepper_orders.record` with an empty output directory to record again. The evidence check and gallery are available through `python3 -B -m tools.pepper_orders`.
