# Linden · private English preview

**Historical reference only.** Please skip this build for play and hardware testing. The [Rowan audit](rowan-recovery.md) found conflicts with native graphics and battle data.

[Playable ROM](../build/latest-build/RS3-English-Linden.sfc) · [IPS patch](../build/latest-build/RS3-JP-v1.1-to-English-Linden.ips) · [Screenshot comparisons](../work/linden-preview.html) · [Replay results](../work/linden1/results.json) · [Previous preview](preview-aspen.md)

Open the 4 MiB ROM directly in your emulator, or apply the IPS once to a clean, headerless Japanese Rev 1 image. Keep playtest saves separate. This partial translation now covers 117 passages beyond the pilot across 52 relocated events.

## Where to look

1. [Opening forest battle](../work/linden-preview.html#forest) — Watch the top panel for Feint, Bite and Shadow Weave. Switching the test formation to Whirlwind or Genbu Stance also produced Knee Split. The [action notes](action-linden.md) explain when each English label appears. The lower enemy labels still display Japanese during the attack.
2. [Katarina’s solo victory](../work/linden-preview.html#gains) — Compare all eleven skill increases and the existing MP message. The [growth tests](gain-linden.md) set the starting skill level and usage flags. The game then determines the award. You may see a different result during a regular playthrough.
3. [Julian at the war camp](../work/linden-preview.html#camp) — Keep Julian’s name with Start. After Garuda, watch for Mikhail’s advice about the gear he left behind. The [camp comparison](../work/camp-linden-review.html) includes the following exchange with Monika’s name, delayed input and assisted name edits. The [timing notes](camp-linden.md) explain the shorter wording.

## Menu and number review

The [seven skill lists](../work/linden-skills.html) show how the test produced ジ4 beside Everfrost Crystal. The same pair of cost fields appears in the original Japanese game when the diagnostic list includes IDs that miss the normal skill lookup. [F06](skill-linden.md) documents the cause. The build leaves the cost renderer alone.

The [approved 10-pixel digits](../work/birch-number-spacing.html) remain planned for high-resolution menus. Existing dialogue numbers, battle damage, status displays and costs keep their spacing. Business numbers will be reviewed with translated labels. The [editing log](editorial.md) still tracks “You receive” for the final wording pass.

## Cartridge limits

The six remaining script gaps total 2,783 bytes, including 109 at the end of the primary EF pool and 959 before event 852. The 1,536-byte EF overflow area needs further protection before use in the [8 MiB layout](linden-expansion.md). That experiment uses the complete Linden build. Physical hardware remains untested. See the [release checks](regression.md#linden-preview) for reproduction instructions.

| File | SHA-256 |
| --- | --- |
| ROM | `2bccd31bf2c94a25dc048131f683fd8632695f73736b682c95d805cdba70466c` |
| IPS | `87eee474b29eafc00ceea22d9ec1c8bae97cc0cc56e78fe8aaa1aafb787e5a0d` |
