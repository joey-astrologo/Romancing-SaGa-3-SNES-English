# Ellen’s decision at Thomas’s table

[Before and after](../work/savory-loanne/paired/index.html) · [Five holds](../work/savory-loanne/paired/index.html#words) · [Measurements](../work/savory-loanne/paired/results.json) · [Lovage](lovage.md)

The experimental image adds 20 Steam records containing text in events 46B, 46C and 46D. Two further records, 49224 and 49228, each supply one space in Ellen’s timed response. They are verified against the Japanese script and used in the sentence, but excluded from the new total of 553 records in 188 scripts. Cumin’s eight-opening audit remains separate. The trial still inherits Sorrel’s provisional layouts.

## What the recordings show

Both controller routes begin with fresh SRAM and Ellen renamed Luna. Each runs on Lovage and Savory. Ellen first visits Khalid and Julian before approaching Thomas on frame 226,816. The early Down press while Sarah is talking does not change the answer. A Down press at 228,326 changes the selected answer. The same input tape runs on both images for each route.

| Answer | Return to play | Result | Frames per build |
| --- | ---: | --- | ---: |
| You can’t! | 231,694 | Thomas and Sarah leave. Ellen then recruits Khalid and regains control at 234,033. | 234,527 |
| All right. | 229,254 | Thomas joins in slot two and Sarah in slot three. | 229,616 |

The 464,143 frames per build agree on the entire approach, buttons, map, position, activity, event order, clock, random cursor and party data. The comparisons allow the script cursor, script limit and working memory to differ. Short Japanese name and place calls temporarily increase stack depth. The English renderer handles those substitutions locally. The recruitment calls still agree.

Another 18 pairs start from a checkpoint. Both choices work with default Ellen, typed Ellen, Luna, I, W, Li, EllenA and eight W’s. Two assisted cases change the initial flags to enter 46D when Sarah has already left. These add 67,800 frames per build. The combined check uses 304 screenshots and verifies the lettering of 160 English windows. The animated decorations can differ outside the text. The background checks restrict those differences to the two known areas at each camera position.

The first prototype included the choice command twice. It delayed both outcomes by one button press. The final version uses one choice command and the original branch target. The wider four-row window in 46D also lets Ellen apologize using Steam’s own pause. The Japanese line in 49261 inserts the player’s name. Steam omits it, so the trial follows Steam. Both live addresses in 46B keep the player’s spelling and punctuation.

## Timing and storage

The five 2B 08 holds each last 18 frames. The English version holds after “become...”, “quite”, “the”, “grown” and “up”. They begin one frame earlier, on the same frame, then two, three and three frames later than their Japanese counterparts. Both scripts are ready for the same advance. The existing pause in the middle of 49206 is preserved so that Sarah’s objection still takes three advances.

| Script | File offsets including separator |
| --- | --- |
| 46B | 53F830–53FAEF |
| 46C | 53F0E0–53F26C |
| 46D | 53EE80–53F063 |

The final separator of 46D immediately precedes a possible reference at 53F064. Do not extend this allocation. The rejected 53FC88 region contains earlier work from 53FD19 onward. The new code verifies the original cartridge bytes as well as the two copies in the expanded image. The selector and marker probes cover 3,072 and 229,379 routes, respectively, including 293 new marked blocks.

## Reproduction

Use `python3 -B -m tools.savory_check` to verify the saved evidence and refresh the gallery. Run `python3 -B -m unittest tests.test_savory tests.test_lovage tests.test_sumac tests.test_pepper_walk tests.test_cumin_progress tests.test_pepper tests.test_carob tests.test_cumin_travel` for related regressions. To capture new evidence in a fresh directory, use `tools.savory_run.record(root)` followed by `tools.savory_run.assisted(root/'names')`. The checker reads `work/savory-loanne/paired`.

Private emulator trial SHA-256 `23397c46d32b20d5f46169441dbb107134dd88b7ec3a85b9ae6a45575d347327`.
