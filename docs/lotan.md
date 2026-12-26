# Thomas’s controller route

[Replay comparison](../work/lotan/kitchen/index.html) · [Measurements](../work/lotan/kitchen/results.json)

The original 137,415-frame Cumin recording reaches Pidona and event 532. Replaying the identical controller file on Redbud first changes a working RAM hash at frame 6,870 in Thomas’s kitchen. The first difference outside that hash is the clock at 25,655. The route eventually misses the expected map and ends in B44. This demonstrates a replay divergence. It does not establish that a player cannot progress.

## What caused it

The live-name compositor added for Katarina’s palace meeting also handled the kitchen script in bank 53. Even ordinary static text incurred extra work. The first experimental fix restored the ordinary path but used an incorrect fallback address in a shared reader. Mesen caught it at bank 53, cursor 0000, mode 16. That attempt is excluded from the build.

Lotan uses the original text path for addresses 8400 through 86FF. The sole active script there is the kitchen, 84B. The higher addresses still use the live name compositor. The new code occupies 47 bytes of the old marker map copied to CC30 by Dill. All original script bytes and current masks stay in place. The threshold branch supplies the carry for subtraction, and only the low byte of the mask needs to go on the stack. After the bit index calculation, the high byte is already zero.

## Evidence and limitations

The new CPU fixture checks 57,360 combinations in banks 53 and 55 against two controls. The first is Redbud. The second restores just the previous static reader jump on Redbud for timing comparison. Every dispatch decision matches Redbud, including five name cells at both supported test depths. The 1,536 kitchen probes at modes 0 and 15 match the old path. Other allocated text keeps Redbud’s timing within one 40-clock memory refresh. The additional 74,184 cases cover all banks and the entire 4D marker table.

The unused bank 55 fallback from 8700 to 9BFC takes 16 extra master clocks. The final three empty positions in each bank now return via a longer path. The checks reject any selector that would put text there or any new script in the kitchen range. The three reserved marker bits must remain zero.

The corrected trial matches Cumin on every recorded event, position, script address, button, party data hash, clock and random cursor. The complete RAM hashes differ on 1,537 frames. The seven palace recordings match all 84 reference pictures, including four supplied custom names, and retain the same input windows. The checks cover recorded gameplay and specific names. Other routes still need the full opening audit.

Run `python3 -B -m unittest tests.test_lotan` to check the retained evidence. The isolated repair is `ca136c10`. The test fixture changes only emulator copies.
