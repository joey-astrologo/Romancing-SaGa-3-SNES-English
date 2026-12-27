# Begonia · Yarmouth, the bandit and the Everfrost Crystal

[Comparison gallery](../work/begonia/index.html) · [Evidence](../work/begonia/verified.json) · [Progress](../work/cumin/progress.html#pace)

## The bandit's offer

The [original Japanese third offer](../work/shorts/stock/third/menu3.png) promises 3,000 aurums. The native event writes B9 0A 00, or 2,745, before dispatching the choice. Mesen accepted the third offer on an untouched Japanese v1.1 image, on Seagrass and on Begonia. All three wallets ended at 2,845 from a starting value of 100. Preserve the Steam promise and the original behavior until the owner reviews it.

| Choice | Promised | Wallet after the decision |
|---|---:|---:|
| First | 1,000 | 1,100 |
| Second | 2,000 | 2,100 |
| Third | 3,000 | 2,845 |
| Refuse all three | — | 100 |

The Seagrass and Begonia checks stop at the original transfer after payment or the battle command after refusal.

## What the other fixtures establish

The Yarmouth pub samples use the entrance table at F8:4E61 for local jump 5. Mesen reads the door at 4E7A and enters map E3. Neither a natural trigger nor a complete cast has been established for 634 and 635. The assisted Japanese scene put several bubbles across the edge of the screen. The first confrontation now uses the upper window and leaves the player's interruption below. The second keeps the question visible during both choices. Test the actors, speaker placement and event availability on a normal visit in Phase 7.

The tests also cover Robin's two recruitment answers, two temple menus, the three timed prayer lines, the sea view, a rescue, the Show of Wonders and a fairy spectator. The snowman reacts to an empty inventory, accepting the crystal and refusing it. Giving the crystal clears the item and sets the same quest byte in both builds. The pub and circus each use one added manual pause to preserve the Steam wording.

## Cartridge checks

The [allocator](../tools/field_blocks.py) writes to the existing bank 75 reader. Each half of the 64 KiB bank has a separate 4,096-byte marker table. Tests exercise a write across the boundary, guard the original mirror and reject occupied or out-of-range bits. BF4 is reserved for the final part of 634. The other field pools retain their previous allocations.

The ledger counts 70 distinct Steam records in 15 original scripts. Two short exclamations share a single SFC run. The 22 paired Mesen cases compare 73 screens, 86,683 text pixels, 20 selections, quest bytes, script transfers and delays. They cover all 69 rendered text runs. The stock third offer is an additional check.
