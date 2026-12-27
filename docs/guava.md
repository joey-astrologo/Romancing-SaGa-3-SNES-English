# Guava · The Ake trade and Tatyana’s eight aliases

[25 screen pairs](../work/guava/index.html#scenes) · [Evidence and hashes](../work/guava/verified.json) · [Regression tests](../work/guava/tests.log)

Use the private 8 MiB ROM or apply the IPS to unheadered Japanese v1.1. Rebuild with `python3 -B -m tools.guava`. The capture helper is `tools.ake.capture` for Marula and Guava.

| Event | Steam records | Mesen checks |
| --- | --- | --- |
| 6B3, 6B4 | 41920, 41932, 41957, 41959, 41974, 41984 | No root, five leader replies, both choices, full bag |
| 8D1, 8D2 | 17955, 17966, 17980 | Recruitment via 8BE, all eight aliases and a party of six |
| 8E7 | 18210 | Standalone reply through the shared 8D0 reaction |
| 70E, 70F | 46847, 46883 | Ryblov by road and boat |

The game still tries to give the twig before taking the root. All six trade checks compare 336 bytes of account data on both builds. Only the two successful exchanges change the inventory. Both full bags retain all 32 slots.

The original draw selects slots 33 through 40. Guava reads the chosen ID through a temporary pointer at EF20. The party routine reloads EF20 before using it. All eight controlled draws and the unforced draw produced the same IDs on both builds. The one unforced example drew 16 and recruited Sherbert.

All 24 text variants appear in the 41 checked screens. The 19 paired cases compare choices, script calls and quest state. These assisted tests run in the opening room. They bypass map transfers 1193 and 1192 and run the departure routines. Check the actual entrances and the caller of 8E7 during Phase 7.
