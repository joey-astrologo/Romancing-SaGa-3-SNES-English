# Flax · Thomas and Muse

[Before and after](../work/flax/index.html) · [Town](../work/flax/644a4cda/town/index.html) · [Workshop and guest room](../work/flax/644a4cda/workshop/index.html) · [Exact results](../work/flax/verified.json)

Private 8 MiB ExHiROM based on Lavatera 41ea470e. Apply the IPS only to a clean, unheadered Japanese v1.1 image. Hardware checks remain deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Flax-ExHiROM.sfc) | 644a4cda319c0ac49bb24b473ed5604631b62dcd6dc7974a3ffe61a55d0199b5 |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Flax-ExHiROM.ips) | 44100d6375cecaacd4f668cb6d21d5406ea14178a97de77a5f1cc6536cf46f61 |

## What changed

Seven residents in 53A–53E, 540 and 541 have English conversations. Six controller routes from Katarina’s ferry trip include both floors of the house. The upstairs Great Arch reply has a wider window and the marquis’s reply uses its Steam pause. Both conversations return control on time.

The visit to Muse in 54E covers 25 Steam records, six already counted on other branches. The two pause-only rows carry no words. The four ellipses in Thomas’s introduction follow the original beats. “You see, in Loanne...” precedes the transition within 66458. Four extra manual stops preserve the full text. The isolated comparison checks all 33 English panels with four names, plus a separate 13 visits to guard the other seven heroes’ dialogue.

521–526 add nine records, including the artisan’s plea, Thomas’s request to look around and the guest-room choices. The gallery distinguishes the ordinary walk and the assisted flag and role tests. Across 25 pairs it checks 77 English panels, including refusal and a full party. A71–A74 still switch back to Japanese when assigning an artisan.

## Reaching the same ending

[The controller replay](../work/flax/index.html#return) follows Luna from power-on to the end of the rescue in 169,771 ticks. Only four extra A presses precede the third victory. An enemy approached 34 frames later after the first win. The same return inputs then met a roamer. The new recording waits longer at the stairs and changes the return walk between 165206 and 168849. The three victories occur at 155427, 157510 and 163739. Charl’s thanks still take the original inputs. Thomas ends alone in Old Town with 2,624 aurums and flag 48.

At 150060 the walk leaves the seated dialogue test. Resuming the earlier entrance on Flax reproduces the full Nigella trace and images. Resuming the new entrance on Lavatera reproduces the new gameplay and captures. Together those checks compare 39,422 additional ticks. No enemy code or game state was adjusted to make the walk work. The two wall lights at 146320 and 147420 match the earlier animation four frames earlier. The following two comparison frames match without an offset.

## Bank 75

The [reader study](../work/cosmos/live/results.json) covers every offset, both bitmap extremes and real Help scripts in both halves. The dispatch uses an existing carry result and both halves use the live-name compositor. The two bitmaps are at 74:AC50 and 71:AD10. The combined build checks 1,198 bank 75 and 2,027 bank 4F positions, 670,213 routing probes and 27 save reloads. The IPS round trip must produce the exact image.

Recheck retained evidence with `python3 -B -m tools.flax_stage`. Generate galleries with `python3 -B -m tools.flax_report` and run `python3 -B -m unittest tests.test_flax tests.test_cosmos tests.test_cumin_progress`.
