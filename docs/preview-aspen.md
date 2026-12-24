# Aspen · private English preview

**Historical reference only.** Please skip this build for play and hardware testing. The [Rowan audit](rowan-recovery.md) found conflicts with native graphics and battle data.

[Playable ROM](../build/latest-build/RS3-English-Aspen.sfc) · [IPS patch](../build/latest-build/RS3-JP-v1.1-to-English-Aspen.ips) · [Screenshot comparisons](../work/aspen-preview.html) · [Camp reader](../work/aspen-camp.html) · [Replay results](../work/aspen3/results.json) · [Previous preview](preview-birch.md)

Open the 4 MiB ROM directly in an emulator, or apply the IPS once to a clean, headerless Japanese Rev 1 image. Keep playtest saves separate. This is a partial translation. The 52 relocated events still include 116 translated passages beyond the pilot. This pass revises four existing passages and adds a battle message.

## Where to look

1. Start as Mikhail and press Start to keep his default name. Watch the gap around Monika in “Monika, you risked” and “Monika further north to”. The [reader](../work/aspen-camp.html) jumps to each changed screen. The [comparison with edited names](../work/camp-aspen-review.html#edited) includes both short and eight-byte substitutions. Edited names can still have extra room after the original comma.
2. Compare the [76-aurum win](../work/aspen-preview.html#payments) with Birch. The number and the rest of the sentence now use the same Bold lettering. Only 76 is earned in this fight. The other twelve amounts test the renderer with substituted digits after the game credits the wallet.
3. Look at [HP Increased!](../work/aspen-preview.html#hp) in Katarina’s victory bubble. The ordinary assisted Gwayne fight starts at the HP cap and gives WP. A test with a lower starting maximum lets the game grant the HP increase. The [item and formation checks](battle-aspen.md) also cover a full bag, stacks at 98 and 99, and four alternate party layouts.

## What is still open

High-resolution menu digits remain scheduled for the [approved compact fixed-width treatment](../work/birch-number-spacing.html). The business game needs English labels first. Existing field dialogue numbers, battle damage, HP, LP, resource displays and command costs retain their previous spacing. The [editing log](editorial.md) tracks “You receive” and the stray mark on the Skills test page. Other HP bubble positions, remaining attack panels, later battles and physical hardware still need testing.

The separate [8 MiB experiment](aspen-expansion.md) uses the earlier Birch image to isolate the effect of moving the script pools. The playable build retains six script gaps with 2,855 bytes total and 959 bytes adjacent to the camp. See the [release checks](regression.md#aspen-preview) for how to repeat the comparisons.

| File | SHA-256 |
| --- | --- |
| ROM | `d040f1a5d406103f5252bf9ae3f67f778bac2f84eebdc0af74d7202b2b66cdff` |
| IPS | `9f0eb7c5f5863858af4b0824f55b2d78130d0615d26ea3cbde40c206bfb90f91` |
