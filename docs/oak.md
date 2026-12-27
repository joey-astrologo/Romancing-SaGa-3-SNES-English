# Oak · Monika’s wedding and palace conversations

[72 screen pairs](../work/oak/index.html#scenes) · [Evidence and hashes](../work/oak/verified.json) · [Regression tests](../work/oak/tests.log)

Use the private 8 MiB image or apply the IPS to unheadered Japanese v1.1. Reproduce with `python3 -B -m tools.oak` and the stored screenshots. To capture in fresh folders, use `tools.betrothal.capture` with Walnut and the candidate for every key in `ROUTES`.

## The Duke’s proposal

Event 424 previously rendered 51245 in English. Oak covers all thirteen Steam records in the visit. The opening exchange uses the unused A4D helper and returns before the first map change. The Duke’s story about Mikhail has two manual pages. The second stays visible until the next button press. Both panels close during the fade so the greeting is gone when Mikhail returns. The original waits and the two map changes remain in the ROM.

The existing decision in 425 still calls 426 on acceptance. The chancellor objects, Mikhail gives Julian his orders and Monika hears the final line about duty. The escort request in 51524 breaks at the end of the first sentence to retain both SFC pauses. Both 426 and 429 still call 427, which selects its own wide preset before the shared farewell.

## Monika’s decision and the palace

Events 42F and 430 handle Julian’s greeting and Monika’s two choices. Julian’s version in 43C uses its own Steam lines. Both call 431. The original relationship test decides whether to display the thanks. Julian’s leader flag selects the live name when he is the protagonist. On Monika’s route the line uses Julian’s fixed name. Both branches rejoin the original caller.

Events 432–438 handle visits with other protagonists. The tests cover both forms of address, Mikhail’s presence, a full party, both answers to the invitation, Katarina’s hairstyle and whether Monika has already commented on it. Steam gives no English for the pause in 52020. Keep the greeting visible during the wait. The shorter reunion goes directly to the final line afterward.

## Assisted tests

The 24 paired Mesen runs enter the events in the opening room. The fixture skips transfers 112E and 112D for the Duke’s visit. The verifier checks 151 English screens, 206,302 text pixels and all 55 rendered variants across 52 Steam records. It compares nine menu selections, automatic waits, quest flags and returns or handoffs on both builds. The cases use stock names, Luna and eight W’s.

In Phase 7 check the actual maps, actor movement, the timing of the announcement, party changes, escape and voyage. These tests stop before the relevant recruitment calls or the transfer to 427. The existing [Julian and Monika comparison](larkspur-guardian.md) covers the earlier farewell implementation.
