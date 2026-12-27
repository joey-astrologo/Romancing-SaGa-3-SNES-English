# Blackberry · Phase 5 release

[21 before and after pairs](../work/blackberry/index.html) · [Measurements](../work/blackberry/verified.json) · [22 release tests](../work/blackberry/release-tests.log) · [9 report tests](../work/blackberry/dashboard-tests.log) · [Dream timing playback on Loquat](../work/loquat/7d4b51e7/items/index.html)

[Private 8 MiB ROM](../build/latest-build/RS3-English-Blackberry-ExHiROM.sfc) · [IPS for unheadered Japanese v1.1](../build/latest-build/RS3-JP-v1.1-to-English-Blackberry-ExHiROM.ips) · [Progress](../work/cumin/progress.html)

Blackberry combines [Loquat](loquat.md) and [Bilberry](bilberry.md) on Damson. Applying the staged IPS to the Japanese v1.1 image reproduced the staged ROM byte for byte. The count rose from 3,006 to 3,022 distinct Steam records and from 1,217 to 1,220 scripts. The diagnostic labels are SFC-only and counted separately.

## Approved decisions

* Registering in Zweig on the same frame can draw different opponents. The owner approved this variation with the original draw logic intact. All three confirmation frames per image produced valid, different brackets. The first four random calls in the draw use the existing video counter sampler at C5:F669. Damson and Blackberry match on the relevant routine bytes. The registration inputs, return to the menu, medal, 10,000 aurums and quest flags agree. The separate Mesen hall fixture enters after registration. The matching hall trace covers the first fight with the same initial roster. It cannot establish the same roster after playing through registration.
* The owner chose 2.7 seconds for the opening message in Muse’s dream. All eight item combinations pass on the combined image over 21,844 paired ticks, including 24 English panels. The earlier Loquat recording compares 1.1 and 2.7 seconds. Damson's unchanged control files are shared with that comparison.

## Inventory reconciliation

### Ending confirmation on the released ROM

[Spoiler-controlled gallery](../work/blackberry/ending/index.html) · [Measurements](../work/blackberry/ending/results.json). Mesen ran 18 assisted epilogue and recital scenarios, the closing voyage and the staff roll on Blackberry. The 104 story screens, eight final party panels and 18 staff cards showed English. The ship reached the first card. A separate staff replay reached the final logo. A continuous route from a normal save through the final boss remains for Phase 7.

Two historical comparisons require context. In Julian’s homecoming, Steam 32541 moved three pixels down. The top and bottom edges moved from 115 and 166 to 118 and 169. All white pixels matched after the same shift. The [release check](../work/blackberry/ending/review.py) measures those edges and adjusts the expected position for this line only. Six battle samples differed from Snowdrop in the animated effects. All 18 credit cards matched Snowdrop pixel for pixel, including 37,786 lettering pixels. The scene order, battle durations and logo timing agreed. Keep these observations for Phase 7. No change to either release file or to the historical tests.

### Script checks

Ten credited events begin in the original script data. All 543 original written characters occupy 15 regions covered by the speaker replacements, forge skips, Sitrep transfer and tournament calls. The six tournament regions cover 189 characters. The test shortens a skip on a temporary image while keeping its call valid and detects the first exposed character at FB:9757. This checks original boundaries. The speaker and gameplay tests check the actual transfers.

The combined build has 1,274 field scripts checked through the selector scan, plus the six separately checked speaker entries. The renderer accepted 68,201 and 312 markers respectively. The [opening and quest review](../work/damson-scope/index.html#scope) was repeated against Blackberry using the historical event IDs. All 64 selected script bodies match. The checks also cover the [final battle handoffs and epilogue](sloe.md), 44 zone and movement calls, 2,699 actor interactions and the [speaker paths](loquat.md). No literal text remained on the 38 original event paths followed from movement and zone triggers before a replacement.

The Japanese archive has 556 choice sites. There are 513 direct English sites and 19 other selected sites including dynamic labels and two dormant choices. Shared name lists supply 16, forge helpers supply four and the original speaker redirects supply four. Zweig’s three choices now run through 7AD. The five queued menus retain all 17 action words. The ten 4F16 commands keep their original ranges. Their nonzero offsets lead to 28 distinct events. Twenty-five contain English markers. Three select the Professor's encounter order. The original control scripts still call the same four encounter handlers.

Of the eight exact source matches held for Loquat, seven are now credited. Steam 7818 matches the town name inside greeting 82439. It earns no separate credit. All eleven tournament entries match the compiled wording after removing whitespace, pauses and case distinctions. Ten have text comparisons in the registration and reward checks. The hall verifier checks the eleventh announcement separately. Seven ordinary uncredited script IDs remain. Six are handled inline and one invitation is beyond a return. The nearby-match list now contains only that invitation and its dormant caller text.

These checks cover known entry points. They cannot exclude computed calls outside those paths or establish natural access to every branch. Phase 6 is the discussion of playthroughs, imported saves, rare debug commands, hardware and editing. Full testing awaits approval. Keep any newly identified player-facing Japanese in the implementation queue.

Run `python3 -B -m tools.blackberry` to rebuild and verify the private pair and gallery and `python3 -B -m unittest tests.test_blackberry tests.test_field_speakers tests.test_loquat tests.test_sloe tests.test_bilberry` for the combined checks. The test command reads the staged pair.
