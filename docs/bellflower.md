# Bellflower · Town conversations

[Playtest and searchable source comparison](../work/bellflower/index.html) · [Mesen measurements](../work/bellflower/verified.json) · [Tests](../work/bellflower/tests.log)

The [source list](../tools/residents.py) pairs 86 entire SFC dialogue runs with 86 Steam records. It includes short replies reached by a condition, residents on both sides of the sea, the Professor, the captain of Vanguard and two gates with identical Japanese. The northern gate at 3860F5 shares an actor list with Undine’s students. It uses mosesng. The southern gate at 386171 uses mosessg. The same Japanese greeting in several pubs remains outside this batch until its individual caller is identified.

Each source check separates the original command prefix and suffix, reads the Japanese on glyph boundaries and compares the full words. The comparison allows native line and pause placement, ヘ/へ and similar kana, the shared stroke used for 一 and the 水龍/水竜 spelling in the island warning. The compiler uses the Steam English with new line breaks. Every existing interior wait has a corresponding input pause. The Professor also retains a final explicit wait. The normal end of an event handles a trailing Steam pause where the SFC already waits there.

The [checker](../tools/residents_check.py) reads the selectors, command bytes, marker bits and 2,267 Bold blocks in the combined image. The 118 pages use 11,022 script bytes before separators and alignment. Bank 73 has 23,568 bytes available in the current survey. The batch allocator checks the bank reader once per group and rejects a second script sharing marker space with the first.

## Assisted checks

[The Mesen fixture](../tests/mesen/residents.lua) supplies a starting event in Julian’s room. Two cases enter through a parent and follow the original conditions from 5D8 to 5DA and 6B1 to 6B2. The trials compare the 256 bytes at F46A–F569 before and after each conversation. The Flowing Sands notice changes F477 and F4C7. The island coordinates change F4AE. All other samples leave the range unchanged.

A first observer waited for the final glyph exit at C0:1BC2 and timed out when a flag command ended the script. Those commands take C0:1C88. Repeating both cases at their common C0:3756 return confirmed the correct end addresses and state on each cartridge. The fixture accepts no unexplained stalls. The 21 English pictures match all 33,057 foreground pixels. Input is relative to each pause. The sampled exits vary by −26 to +62 frames and include additional English pages.

The examples exercise the original renderer in a shared room. Natural triggers, speaker placement on the actual maps, complete playthroughs and hardware remain for Phase 7. The surrounding quest scenes still need translation. To regenerate the private pair and report run `python3 -B -m tools.bellflower`. For new recordings use `tools.residents.capture` with Starflower and the result of `tools.residents.trial()` in an empty recording root.
