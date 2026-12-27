# Thistle · The reunion in the Abyss

[Compare both routes](../work/thistle/index.html) · [Verification data](../work/thistle/verified.json) · [Regression tests](../work/thistle/tests.log)

The private 8 MiB ROM and IPS for Japanese v1.1 build from Bramble with `python3 -B -m tools.thistle`. To reproduce the paired Mesen evidence, run `tools.abyss.capture` on both cartridges for each key in `CASES`.

A20 and A22 contain 23 distinct Steam records. A22 already included 44431 and 44444. Count 21 additions and one more script with English. The five new speech helpers use empty selectors with no direct references in the source scripts. They do not count as new story events. The main route keeps the player's live name. The call to the fixed NPC Sarah occurs after the branch to her separate scene.

The five dispatch tables select five, eight, seven, seven and five versions. Steam records 37514 and 37551 supply the two forms of the response after 44256. The Japanese game reaches these through BD4 and B74. The patch keeps B74’s pointer setup and its byte comparison, then selects the corresponding English response. The assisted solo case points EF00 to F319 on both builds. All 62 pages and 1,072 encoded blocks are checked. The 94 paired-run screen checks cover 125,870 English foreground pixels.

The fixture skips the local door, sets the leader, party count and flags, and lets the game choose the scene. The opening map also calls event 000 on both builds. The final marker compares quest bytes and original event delays up to the handoff. Additional manual pages preserve the remaster wording and pauses. The captures use Julian, Khalid, Mikhail, Monika and Sarah. Check final staging, the live party predicate, pacing and battle transitions on normal routes in Phase 7.
