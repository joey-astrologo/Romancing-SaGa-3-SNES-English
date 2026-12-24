# Spruce playtest

**Historical reference only.** Please skip this build for play and hardware testing. The [Rowan audit](rowan-recovery.md) found conflicts with native graphics and battle data.

[Private ROM](../build/latest-build/RS3-English-Spruce.sfc) · [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Spruce.ips) · [Before and after](../work/spruce-preview.html) · [Replay results](../work/spruce3/results.json) · [Script coverage](../work/spruce-script.html) · [Hardware check](hardware-spruce.md) · [Previous preview](preview-linden.md)

Open the 4 MiB ROM in an emulator or apply the IPS once to the clean, headerless Japanese Rev 1 cartridge. Keep a separate copy of any saves you want to retain. This partial translation covers 118 passages beyond the pilot in 53 relocated events.

## What to look for

1. [Character selection](../work/spruce-digits.html) — Switch between the two rosters. Each age now uses the approved ten-pixel columns at 512 pixels. The grid toggle shows how 1 sits in Sarah’s 16 and Monika’s 19. The [change](digits-spruce.md) covers this screen only.
2. [The first forest battle](../work/spruce-preview.html#actors) — Choose Julian and keep his default name with Start. During Feint and Bite, watch the lower name box. [Faye and Lobo](enemy-spruce.md) use the same lettering as the target list.
3. [Stat gains](../work/spruce-preview.html#party) — Watch for HP, WP or MP increases next to the character who earned them. The game determines which awards appear. The [paired tests](gain-spruce.md) include changed formations and an assisted MP case.
4. [The war camp](../work/spruce-preview.html#camp) — After Garuda, advance past Mikhail’s advice about equipment. Julian asks whether they can protect Lady Monika. Her name lines up with the text above and below it. The [name comparison](../work/camp-spruce-review.html#edited) shows the eight-byte case and the [timing notes](camp-spruce.md) explain how it avoids a scroll. The next line is still Japanese.

The 4 MiB image has 2,600 bytes across six script gaps. The largest holds 1,353 bytes. The [expanded layout](spruce-expansion.md) is a separate experiment. Hardware testing is pending. See [regression checks](regression.md#spruce-preview) for reproduction.

| File | SHA-256 |
| --- | --- |
| ROM | `0d7527efeccebd91783ba7a6d66ff3fe5e637c02d389c16cdec697c8defcf006` |
| IPS | `8b2aa3978b959dae1e19d63df67b894ce1d9f2dbdd75bb103292d6dbf01bdb11` |
