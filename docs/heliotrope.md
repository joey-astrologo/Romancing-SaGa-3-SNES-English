# Heliotrope · Army battle reports

[Gallery](../work/heliotrope/index.html) · [Checks](../work/heliotrope/verified.json) · [Tests](../work/heliotrope/tests.log)

Reports 2, 3, 9 and 42 complete the 153 entries with text. The cartridge preserves the Japanese army scripts and the original arithmetic. Reports 2 and 3 display hundreds as full counts. Report 42 displays up to three digits on both pages. The source uses plural wording even for one. Check both sentences at editing.

Survivors Match uses separate sources for the current player, other captains and Leaderless. The original right-hand side starts nine cells later. The new lookup accounts for that offset on all three paths. The earlier trial also caught unrelated masks in messages using bank 65. Selectors 0100 through 012F now use a verified gap. The old matchup fallback remains available for non-army actors.

Assisted Snes9x runs check six total inputs, eight siege inputs, eight default names, seven edited names, other captains and the leaderless case. All 6,999 state samples match Japanese v1.1. The 69 image checks compare the expected letters and verify surrounding pixels. Earlier battle checks cover 38,961 samples and 607 images against Caladium. Natural campaign triggers remain for Phase 7.

Run `python3 -B -m unittest tests.test_army_totals` to check the evidence and `python3 -B -m tools.heliotrope` to reproduce the private pair.
