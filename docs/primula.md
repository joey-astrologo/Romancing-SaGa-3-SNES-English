# Primula · A second field script pool

[Help comparisons](../work/primula/final/index.html) · [Recorded results](../work/primula/final/results.json)

This private study uses Jonquil, with zero new translated records. It checks the mirrored bytes at 4F:1000 through 4F:FFFF and reserves 7,680 bytes at 74:41D0 for one marker bit per consumed byte. Excluding possible long references in both the Japanese source and Jonquil, with eight bytes of margin and aligned endpoints, leaves 55,416 candidate bytes. Computed pointers still require route checks. Keep scripts within one free interval, including the separator.

The comparison for bank 4D moves forward one byte into an existing NOP. The previous 4D reader is unchanged. The new path checks the 16-bit depth and the offset of the byte before the cursor. For offsets of at least 1000 hex it shifts three places and indexes from 74:3FD0. The first legal lookup is 74:41D0. The entry at 54:20D8 ends before the reserved margin below 54:2100.

Each Mesen comparison uses 74,184 samples. The empty map, relocated Help and full map produce 0, 165 and 61,440 hits respectively. Earlier active banks preserve answers and timing within a memory refresh. Fourteen assisted Snes9x comparisons cover 27,720 frames per image and 84 screenshot pairs. All images agree, along with the two pauses and return. A later live-name adapter requires independent verification.

```sh
python3 -B -m tools.primula_check
python3 -B -m unittest tests.test_quince tests.test_primula
```
