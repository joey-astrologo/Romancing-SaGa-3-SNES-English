# Gentian · The four smiths and the business menu

[Gallery](../work/gentian/index.html) · [Evidence](../work/gentian/verified.json)

Private 8 MiB ExHiROM on Hyssop. Use an unheadered Japanese v1.1 ROM with the IPS. Hardware testing remains deferred. Field coverage counts the four conversations and twelve Steam rows. The three business options and shared helper are separate.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Gentian-ExHiROM.sfc) | d654ff7d85ea912ed9dab4e5f144763086a571db99449829e178cd70e06f8617 |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Gentian-ExHiROM.ips) | 47dabdcb5e8836139d29bceb469d2cc45f369ee3e2ef5386b4505b974f77e2e7 |

## Recruiting the smiths

[Four conversations and eight voices](../work/gentian/d654ff7d/smiths/index.html) cover Stanley, Faros, Ryblov and Wilmington. The first visits start at power-on. The recruitment checks set the speaker and workshop flag at a checkpoint and exercise the original weapon assignment. Each artisan has a separate Steam record for the protagonist’s appeal, with the same eight variants. A single subroutine at the previously empty 76E supplies them. The test verifies that the original scripts and actors have no direct references to this slot.

The 36 replay pairs cover 192,540 samples, 264 panels and all 688 new markers. Eight state restores in the middle of the call check another 11,494 samples. Stanley also has a save and cold reload on both images. All 8,192 bytes match, including the recruitment status. This is separate from the 27 standard save reloads.

## Business

[The Pidona comparison](../work/gentian/d654ff7d/trade/index.html) uses the [assisted acquisition fixture](business.md). Steam system 960–962 replace business slots 13–15. The 15 selection tiles now split 4, 5 and 6. Only the group at C4:C2BF calls the new draw code in 6C:1100–16FF. The existing rendering functions continue to serve all other messages. The title, president’s prompt, amounts, companies and submenus remain work in progress.

The verifier checks every colored letter, both directions of cursor wrap and cancellation. It compares 187 acquisition records and 73 navigation records after matching the new draw addresses to the three original message IDs. The fixed panels and amounts agree through Hans Trading’s 83,076 contribution. The moving stripes and coins can vary between identical control runs. A purchase and its subsequent save remain untested.

Use `python3 -B -m tools.gentian_stage` to verify the retained replays and IPS. Use `python3 -B -m tools.gentian_report` to rebuild the summary.
