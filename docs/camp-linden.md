# Mikhail’s supplies at the war camp

[Compare the screens and edited names](../work/camp-linden-review.html) · [Builder and verifier](../tools/camp_linden.py) · [Tests](../tests/test_camp_linden.py)

Linden translates the advice Mikhail gives Julian’s party just before asking them to guard Monika. Event 852 calls 853, which displays Steam line 61177 in the original three-row window.

> I've left you some gear.\
> Equip what you need.

Steam explicitly mentions spare items in the inventory and asks the party to look through them. This adaptation shortens those details to keep both the gift and the instruction to equip it within the Super Famicom timing. The original cartridge gives the whole speech a single confirmation. Steam splits it across two waits.

## Timing

The original uses 27 instructions before the wait. The English text draws eight Bold blocks on the first row and seven on the second. One newline and eleven existing one-frame skips complete the sequence. The original wait and clear still follow it.

A longer draft used all three rows and the same number of instructions. It kept the expected timing in the assisted Mesen fixture, but Snes9x repeated four field samples while rendering the second half. Julian’s wait started at frame 26,907 instead of 26,903. The shorter wording restores the original timing on both Julian input schedules.

| Checkpoint | Snes9x Julian, both routes | Mesen, all three name cases |
| --- | ---: | ---: |
| First draw | 26,876 | 13,856 |
| Wait for input | 26,903 | 13,883 |
| Advance | 26,911 | 14,022 |
| Read Monika’s name | 26,914 | 14,025 |

## Storage and live names

Event 852 is unchanged. The new speech occupies 106 bytes starting at `EF:745A`, replacing 34 bytes. The following nine events move forward by 72 bytes with their contents intact. The EF pool now uses 8,083 of 8,192 bytes. The preview covers 117 passages across 52 events. The 15 new Bold blocks bring the marker count to 1,615.

The [existing name guard](../asm/camp_guard.asm) uses the new return address `EF:74D1` and exclusive limit `7665`. The name lookup is at `EF:74CF`. The following reply waits at `EF:7533`. The caller still resumes at `ED:6A83` with limit `6A92`. The selector probe checks all 3,072 lookups. CPU probes check 1,540 markers in the main pools and 75 in the overflow regions.

## Evidence and limits

The Snes9x checks use controller input from power-on. Julian reaches the exchange on both input schedules. Mikhail and Khalid provide additional controls on other branches. Across all four routes the verifier compares 71,020 field samples per cartridge after mapping relocated addresses. The two new captures at frame 26,908 must show the expected ink with unchanged pixels outside the text area. The other 143 screenshot pairs must match byte for byte.

The [Mesen room fixture](../tests/mesen/camp_aspen.lua) redirects an interaction in Katarina’s room into event 852. Its [nested name check](../tests/mesen/camp_guard.lua) uses the default name, a three-byte edit and an eight-byte edit. The edits temporarily replace WRAM during lookup and bypass name entry. Each run lasts 16,500 frames. The verifier checks the call at frame 13,809, each draw and wait, the live name buffer and renderer, inventory grants and the return at frame 15,288. It verifies the new page’s tiles and visible text, excluding animated scenery outside the assisted window. The other 34 page dumps and the separate guard window must match Aspen exactly in each case.

## Branch after the exchange

The ordinary Julian run switches to 854 at frame 26,997, starting at `FC:29F4`. Its next speech is line 61311, which includes Monika’s live name. The assisted room run instead stays in 853 for the conversation with Thomas, including lines 61239, 61252 and 61274. The two paths share the supplies exchange. Evidence from the room after this branch should be kept separate from Julian’s route.

## Reproduction

These commands run the tests, generate fresh standalone captures and recheck the recorded standalone run, respectively. The project’s local game inputs, assemblers, emulators and message database are required.

```sh
python3 -B -m unittest discover -s tests -p test_camp_linden.py
python3 -B -m tools.camp_linden
python3 -B -m tools.camp_linden --recheck work/camp-linden/final
```

The dialogue-only SHA-256 is `3401d27cc73502f21621942541d0227ae082439c969eaa618d1902f1f6fe4724`. The integrated replay uses the same verifier against Aspen.
