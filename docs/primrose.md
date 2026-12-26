# Primrose · Pidona and Loanne

[Combined gallery](../work/primrose/index.html) · [Verification data](../work/primrose/verified.json) · [Timing notes](hibiscus.md#government-help)

The build adds 32 Steam field records across seven scripts, bringing the total to 742 records in 248 scripts. The last eight-opening audit still describes Cumin. The new command fixes are counted separately.

* [The Pidona workshop](pidona-workshop.md) covers 505–508. The controller route recruits Nora. A separate replay declines. Assisted choices cover seven additional speakers and the two pirate branches. The line in 50A after declining remains Japanese in this build. The full 32,830-frame recruitment log and the 54,350-frame Yarmouth control log match their individual reference recordings byte for byte.
* [Government Help](../work/hibiscus/help/index.html) covers 951–953 and their five callers. General and Domestic each gain one button pause to retain Steam’s wording. Military already had both pauses. The loader initially advanced twice after a full line in General. The final version verifies the visible letters on all six pages. The comparison covers 22 assisted visits and bypasses. Natural access with Mikhail remains open. Two lights in the background differed by one frame after returning on maximum-rating paths.
* [Defend and return](../work/primrose/trial/battle/index.html) covers 15 command positions across five menu states. The two cold routes and the earlier five-command returns remain unchanged. The two battle images differ only by the [Narcissus](narcissus.md) layer. The four regions used by this layer avoid the new workshop and Help scripts.

The [builder](../tools/primrose.py) rebuilds each layer from its own parent, rejects overlaps, compares the parent bytes on all edited spans and verifies order independence. The 8 MiB image passed 12 boot cases, 3,072 script selectors, 473,605 character probes and 12,288 high-bank edge checks. The save tests include nine writes, 27 reloads, 171 screenshot checks and six earlier save imports. Hardware checks are deferred.

Run the following from the project root to verify the retained evidence and regenerate the private files.

```sh
python3 -B -m tools.primrose_stage --stage
python3 -B -m tools.primrose_report
python3 -B -m tools.cumin_progress --report-only
python3 -B -m unittest tests.test_primrose tests.test_cumin_progress
```
