# Rowan private playtest

[34 screenshot pairs](../work/rowan-preview.html) · [Translation coverage](../work/rowan-script.html) · [Equipment](../work/rowan4/tech/index.html) · [Crowns](../work/rowan4/crowns/index.html) · [Victory payments](../work/rowan4/wallet/index.html)

**Verified in emulators.** Open the [4 MiB ROM](../build/latest-build/RS3-English-Rowan.sfc) or apply the [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Rowan.ips) to an unheadered Japanese v1.1 ROM. Applying the patch recreated the tested ROM byte for byte. [Verification results](../work/rowan4/results.json). Physical testing is pending.

Rowan includes Hazel’s changes. It has 130 translated passages beyond the pilot across 56 relocated events. The game still mixes English and Japanese. Keep existing saves separate and make a backup before testing. Earlier builds have [known conflicts with native data](rowan-recovery.md).

The [story check](../work/steam-fidelity/index.html) flags 17 earlier adaptations and the [pilot check](../work/pilot-fidelity/index.html) flags four. These are comparisons with default names, ignoring whitespace and pause placement. The later council trial is separate.

## What to look for

1. Choose Julian and press Start to keep the default name. After the forest battle, open Equipment. Cycle through six party members and return to Julian. Watch the HP, LP and WP values as the number of digits changes. The gap on each side of the slash in 9/9 is five pixels. MP still has the old digit spacing in this build.
2. WP and MP labels leave room for the crown. The [Katarina comparisons](../work/rowan4/crowns/index.html) set temporary point totals to test both crowns. The preview does not change your party’s totals.
3. At camp, Julian’s invitation and Monika’s response should advance normally. [Thomas’s exchange](../work/camp-hazel-review.html) uses “Our trek to Podorui.” The [other branches](../work/camp-rowan-review.html) show Ellen, Sarah and Monika. These last comparisons use an assisted room. They do not prove each scene’s final position on its own map.
4. Victory payments now show one through four digits. A payment of 76 with 9,925 on hand credits 75 and triggers the English warning. The text reports the offered amount. Wallet limits and rewards are unchanged.

Follow the [hardware checklist](hardware-rowan.md) for the optional second cartridge. The [earlier source comparison](preview-hazel.md) records the intermediate evidence.

| File | SHA-256 |
| --- | --- |
| 4 MiB ROM | `8f3339f39e014a994b900ffd7bb7f6bd70d3c9b8557c8d34c32f18ec145b8732` |
| IPS | `8e71f733b299fd7ce4d65054ee35201fe0b518a6324be3022763e8366eb86300` |
