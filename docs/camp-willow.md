# Mikhail defends Count Leonid

[Compare the windows](../work/camp-willow-review.html) · [Builder and verifier](../tools/camp_willow.py) · [Name renderer](../asm/camp_willow.asm) · [Tests](../tests/test_camp_willow.py)

Mikhail’s question on line 60972 stays in the upper window while [Monika answers](camp-maple.md) below it.

> Don't be so quick to judge.<br>
> Count Leonid is more trustworthy<br>
> than most humans.<br>
> Monika, any qualms?

The SFC script gives this exchange two pauses. The Steam adaptation adds a third pause and a sentence about Leonid’s long friendship with Loanne. The English patch follows the original two pauses, keeps Steam’s opening admonition, and condenses the question to fit the remaining space. The added Loanne history is omitted. Neither the Japanese script nor the patch requests a place name here.

## Names and timing

The cartridge reads the fixed character slots FE and 08 in English order so the title comes first. Count takes two double-byte Japanese glyphs and Leonid takes five single-byte glyphs. The guard checks the event, saved cursor, buffer size, spelling and glyph position. Together the seven draws supply the first 112 pixels of the second row. This includes part of the following phrase so the letters stay continuous across the transition to the five regular blocks.

The first three rows take 34 frames on both cartridges. There are 21 regular draws, seven name draws, two calls, two returns and two line breaks. The fourth row reuses the earlier greeting’s slot 06 and comma handling. The default name and a three-byte edit each take 11 frames including the line break and question. An eight-byte edit takes 16 frames on both cartridges. Edited names use their native glyphs and comma. The three-byte edit therefore ends in column eight, one column beyond the default name. The longest tested name finishes in column twelve of fourteen.

## Controller comparisons

Four paired Snes9x runs begin at power-on with blank FF save data. One Julian run delays a later button press. The verifier checks every dispatch of the speech, both waits and advances, the remaining field trace and the final destination. The pairs cover 71,020 sampled frames. Of 135 screenshot pairs, 123 match byte for byte. In each changed pair, the verifier checks the new lettering and requires identical pixels outside the changed rows.

| Route | First pause | Advance | Second pause | Advance |
| --- | ---: | ---: | ---: | ---: |
| Mikhail | 6,790 | 6,811 | 6,822 | 6,841 |
| Julian, both schedules | 26,110 | 26,131 | 26,142 | 26,161 |
| Khalid | 23,860 | 23,881 | 23,892 | 23,911 |

## Assisted comparisons

The [Mesen fixture](../tests/mesen/camp_willow.lua) redirects an interaction in Katarina’s room into event 852. Two cases substitute a three-byte or eight-byte Monika name in WRAM during the lookup and restore the original name immediately after expansion. These cases bypass name entry. All three pairs run for 16,500 frames.

The first pause occurs at frame 10,642 with the advance at 10,782. The second pause occurs at 10,793 or 10,798 for the eight-byte edit. All advance at 10,962. The verifier checks both name orders, exact nested returns, rendered tiles and visible ink on pages 14 and 15, the other 33 page snapshots, the guard snapshot, surrounding dialogue, item grants and the two-frame escort scroll.

## Storage and reproduction

Event 852 grows by 88 bytes and occupies ED:6043 through ED:6A91. Earlier lookups move with the script. The later Brother lookup stays at ED:66BD. The new renderer occupies 190 bytes at ED:C700. Six masks occupy EF:D251–D3D0 and the seventh occupies EF:822F–826E. A [passive read and execution watch](../tests/mesen/camp_willow_space.lua) found no access to the new storage or the 88-byte extension on the default Maple room route, including HiROM mirrors. This covers that route only.

The 52 scripts contain 115 translated passages and 1,566 markers, including the 25 new draws. Probes check all markers and 3,072 selector lookups. Seven tracked gaps total 2,987 bytes, with just 67 contiguous bytes left immediately before event 852 in its current marker region.

Run from the project root with the local inputs, assembler and emulators.

```sh
python3 -B -m unittest discover -s tests -p test_camp_willow.py
python3 -B -m tools.camp_willow
python3 -B -m tools.camp_willow --recheck work/camp-willow/final
```

The last command rechecks the saved standalone comparison. Its dialogue-only SHA-256 is `cc069a82b21d85b8343926e77e7230512030ddf4525e3152fa72b14014ba343b`. The integrated checks use the same verifier with Maple as their parent.
