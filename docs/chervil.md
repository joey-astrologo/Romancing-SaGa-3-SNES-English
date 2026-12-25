# Chervil · Myules and battle rewards

[Before and after](../work/chervil/cage/index.html) · [Results](../work/chervil/cage/results.json) · [Story tracker](../work/story-map/chervil/index.html) · [Console test](hardware-chervil.md)

The private 8 MiB trial has SHA-256 `bc550644c07ea8c2d238f7a6ce4f03cc85aa65d366baf1e1ede44e8388c9c30c`. The 4 MiB [Juniper Events pair](preview-juniper-events.md) stays separate. Tarragon and Coriander are diagnostic builds.

## What a player can reach

Katarina travels from power-on to the Myules pub. The bartender responds to the party size. Try to remove Souffle and Tatyana answers in a small centered bubble. The two cancellation paths preserve the party. The separate removal check uses a temporary recruit. The 20 party cases cover the live name, other party members and refusals. The eight bartender variants use a speaker switch and the Sarah test includes 12 presses near the first manual pause.

The [reading comparison](../work/tarragon-party/larger/pace/index.html) uses a temporary party member for Robin and the Minstrel. Version B gives their complete replies 134 and 101 frames at 60 Hz. The verifier compares the movies frame by frame with the approved trial. It also checks the small Tatyana bubble, the final party and the return of control. These results cover the Myules pub.

The [cry at the inn](rosemary-cry.md) requires two temporary quest flags. The question stays visible above both options. Tests compare both answers, two voices and 65 files from an ordinary inn visit. The controller takes Katarina from the decision to the blue tent. The seven other [cage replies](../work/chervil/show/index.html) use temporary speaker IDs. See [the route and source](tarragon-show.md) for the original event boundaries. One Steam record has eight voices and counts once. None of the forced visits adds to the opening route totals.

The last line finishes five frames later for Julian and two later for Monika. The event flags follow the end of the line. Eighteen single-frame button tests cover the first accepted A for Julian, Monika and Katarina on each build. All eight ordinary presses close the bubble at frame 22945. The return to town occurs at 23146.

## Battle timing

Thomas's [ten notices](../work/chervil/battle/index.html) cover more HP positions, formation warnings and Cudgel. The paired replay spans 137,415 field samples, 13 victories, 2,519 video samples, 63 CPU snapshots and seven earlier HP cases. The [forest diagnosis](../work/tarragon/forest-diagnosis/index.html) traced two changes in later encounters to an extra check for item 41. The timing fix at 61:E230 restores the earlier path for other drops. The new comparison checks 144 CPU samples across ordinary and destruction cases, all eight item routes and 360 exits. Keep the two failed builds as controls.

The older Squall recordings can return different buffered stills on two runs. Require an archived picture for each numbered frame, the specific announcement and command images, and all 43 matching trace, binary and SRAM files. The spell suite separately checks the 42 announcements and their writes. The save comparisons include nine writes, 27 reloads and six player imports. Physical testing of Chervil is still open.

## Reproduce privately

Use the local source files, previous checkpoints and archived controls. With the recordings present, run the final two commands. The recording steps require fresh destinations. Keep existing evidence intact.

```sh
python3 -B -m tools.chervil
python3 -B -m tools.chervil_counter
python3 -B -c "from tools import chervil as c, tarragon_show_check as sc; sc.edge(c.ROOT/'show',c.read('no_cage'),c.read())"
python3 -B -m tools.chervil_preview --stage
python3 -B -m unittest tests.test_chervil
```
