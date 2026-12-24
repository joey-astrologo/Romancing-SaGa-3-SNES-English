# Willow · private English preview

[Playable ROM](../build/latest-build/RS3-English-Willow.sfc) · [IPS patch](../build/latest-build/RS3-JP-v1.1-to-English-Willow.ips) · [Interactive gallery](../work/willow-preview.html) · [War camp](../work/camp-willow-review.html) · [Replay results](../work/willow5/results.json) · [Previous build](preview-maple.md)

Open the 4 MiB ROM directly in your emulator or apply the IPS once to a clean, headerless Japanese Rev 1 image. Keep a separate save for this partial translation.

## What to look for

- **[Mikhail and Monika](../work/willow-preview.html#camp)** — Choose Mikhail for the shortest route to the war camp. When he defends Count Leonid, his question stays on screen above Monika’s answer. The controller replays also reach this scene as Julian and Khalid. The [translation notes](camp-willow.md) explain how the shorter wording preserves the two pauses.
- **[Enemy turns](../work/willow-preview.html#turns)** — Look at the bottom left for Gwayne or Abyssal Naga and the top left for Gaze, Windup or Spit Venom. The gallery uses [two assisted fights](post-combat.md) with solo Katarina. These encounters require setup to reproduce the exact turns and rewards.
- **[Victory messages](../work/willow-preview.html#victory)** — The brief WP increase appears before Dragon Scale or the 76-aurum award. The [currency comparison](../work/willow-preview.html#digits) tests one through five digits. The battle awarded 76. The other values exercise the display only.
- **[Remaining attacks](../work/willow-preview.html#next)** — Five attack names exceed their existing panels. Select each one to see the original Japanese and the proposed English name. The [width measurements](action-willow.md) show how much space each needs. The separate [Mesen experiment](../work/willow-widths.html) shows how all five would look in wider panels.

## Coverage

The [test suite](regression.md#willow-preview) checks 49 event routes, 1,566 dialogue markers, 27 ordinary reloads and 15 custom name reloads across three cores. The 52 relocated events contain 115 translated passages beyond the pilot. The seven remaining script gaps total 2,987 bytes. Only 67 are available immediately before the camp.

The [8 MiB test](willow-expansion.md) runs separately. Other formations, most victory messages, the business screens and physical hardware still need testing.

| File | SHA-256 |
| --- | --- |
| ROM | `5a3bc92592ded848221e6151ae3125f7452c6374d8ea45190079ada50d73986e` |
| IPS | `bc889da1fbeeb8e7fe1848696ecda294a9f0b2499bea8e9f698312203c25cc41` |
