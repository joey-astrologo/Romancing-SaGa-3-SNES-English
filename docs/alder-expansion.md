# Two live names across script banks

The [Alder experiment](../tools/alder_expansion.py) uses the verified 4 MiB cartridge as the control. It moves 47 scripts totaling 24,364 bytes and 1,551 English block markers, and repeats the [Spruce bank checks](spruce-expansion.md). Julian’s entire 300-byte event stays at EF:8800. The dispatcher now also calls Julian’s text handler in E3. Moving the main routine to 45:0000 requires retargeting the return from E3 as well as the initial jump. The verifier checks all three E3 fragments and confirms that only the fragment with that return changes.

- All 3,072 selector entries include 53 English hits. There is also a full-directory stress test. The 244,226 cursor probes distinguish the original EF overflow from bank 43. All 39 English markers in 854 execute.
- The [48 scene comparisons](../work/alder1/results.json) match 492 page buffers, calls, windows, stock, slots and timing. Event 722 originally stopped at frame 8,994 in the middle of a draw. A new Japanese reference and both English runs continue to frame 9,120 through the eighth page. The check still compares every recorded command.
- The separate name tests compare 35 pages for each of three versions of 853 and 32 for each of five versions of 854. Tests exercise a renamed Julian, eight Latin letters and two native edits. The three cores also compare field, save and reload.

The SHA-256 of the 8 MiB experiment is `9338f655ec800e8c4f68edc81f4760e3e49be5313ff38425b4473f882a40b654`. Use the [4 MiB preview](preview-alder.md) for ordinary play. The [hardware trial](hardware-spruce.md) remains separate.
