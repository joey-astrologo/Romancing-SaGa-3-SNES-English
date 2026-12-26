# Periwinkle · Return tickets and palace conversations

[Before and after](../work/periwinkle/index.html) · [Evidence](../work/periwinkle/verified.json)

Private 8 MiB ExHiROM on Delphinium. Apply the IPS to an unheadered Japanese v1.1 ROM. Hardware checks remain deferred.

| File | SHA-256 |
| --- | --- |
| [ROM](../build/latest-build/RS3-English-Periwinkle-ExHiROM.sfc) | 6b0e76f3f3db93c4874ce1e99a50b559b997646ffa8740b0bfa389f8cd3874bc |
| [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Periwinkle-ExHiROM.ips) | 9815c676db6f7286b7d94934458e424857b23ea18f5e86c0182cb7eeba3d1af9 |

## Seven return trips

[Port comparisons](../work/periwinkle/6b0e76f3/ports/index.html) cover 21 records containing words. Steam combines Leave with the preceding destination at Great Arch and Zweig. The two empty records stay out of the count. The player travels to Pidona with Tatyana from Myules. Each outbound trip and all return choices resume from that cartridge’s controller checkpoints without changing RAM. The Ryblov fare sends Tatyana away on the outbound leg. She stays on the other six.

| Port | Event | Choice ready | Control in Pidona | Aurums |
| --- | --- | ---: | ---: | ---: |
| Ryblov | 708 | 28,018 | 29,810 | 2,000 |
| Wilmington | 724 | 28,018 | 29,810 | 1,900 |
| Yarmouth | 62B | 28,018 | 29,826 | 1,800 |
| Faros | 71F | 28,018 | 29,820 | 1,800 |
| Zweig | 5A0 | 28,027 | 29,822 | 1,600 |
| Vanguard | 610 | 28,176 | 30,477 | 1,600 |
| Great Arch | 684 | 28,184 | 30,639 | 1,100 |

The last two prompts replace the question with the menu after a second advance. B and Leave keep the party at the dock. The alternative routes reach Myules at 29,787 and Ache at 30,555. The combined 31 pairs cover 78,078 samples per side, 53 exact panels and all 90 marks. Each price, position, flag digest, party and control return matches the paired control. Four original temporary name lookups per Pidona reference and five per Myules reference become fixed English lettering. Destination slots are checked against the supplied source. The menu handlers and destination branches are copied unchanged.

The longer greetings change the earliest single-frame A input at Zweig from 27,855 to 27,858 and at Great Arch from 27,855 to 27,856. The 36 boundary probes are on the standalone trial. All standard visits press at 28,000. The seven choice windows start at exactly the original times.

## Loanne and the pubs

[Monika’s quarters](larkspur-quarters.md) covers two normal approaches and 16 assisted visits. The combined image repeats 28,246 samples with 93 captures. The next forest scene is still partly Japanese.

[Five shared reports](../work/periwinkle/6b0e76f3/news/index.html) leave 8B7 in charge of who hears each story. Twelve pairs check 49,184 samples per side. The Gwayne rumor shifts two story updates within the longer text. Both flags agree before the player can move. A second visit confirms the follow-up. The ordinary Seahawk reply is unchanged.

Recheck with `python3 -B -m tools.periwinkle_stage` and regenerate the gallery with `python3 -B -m tools.periwinkle_report`. To recreate standalone ferry evidence, run `paired` then `boundaries` from `tools.verbascum_run` on the same fresh folder with Delphinium and its ferry overlay.
