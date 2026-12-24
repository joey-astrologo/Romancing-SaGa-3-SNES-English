# Rowan experimental 8 MiB layout

The [Rowan verifier](../tools/rowan_expansion.py) moves 46 scripts totalling 24,441 bytes, with 1,592 marked English positions. Three lower half-banks hold the moved text. Code, graphics and the event directory have separate ranges. The upper halves retain their original mirrors. The event copy in bank 43 calls resident EF scripts including 855–857. The 66-byte wallet entry at E1:7F66 and the ED battle and name routines stay in place.

Recheck the 3,072 real and synthetic event slots, 244,226 cursor cases, the 51 paired scenes and save and reload on three cores. The nested Ellen and Sarah calls exercise two punctuation positions that direct playback skips. Compare five Julian variants, five Thomas variants and seven further character and name combinations. The [camp report](camp-rowan.md) identifies the assisted setups.

The subsequent Juniper experiment overrides one additional directory entry to read the original Japanese event 858 from 42:4000. It leaves all Rowan English markers and the original script intact. The change is isolated from both Rowan playtest files. The two routes of interest are Mikhail’s nested 85A call and Khalid’s 859 transfer.

## Adjusted hardware comparison

Use the [adjusted 8 MiB build](../work/rowan-hardware/RS3-Rowan-ExHiROM-Aligned.sfc) alongside the standard 4 MiB preview for the [hardware checklist](hardware-rowan.md). Its SHA-256 starts with `e352afb9`. The original `885321eb` expansion remains a control. The original expansion changed a sound wait during the forest fight and the random item roll differed. Two extra instructions on the event selector fallback give the same 277 sampled battle states as the 4 MiB recording. See the [forest test](juniper-drop.md) and [expanded regression results](../work/juniper-aligned/results.json). Other controller schedules and a physical cold reload still need testing.

## Combined Steam trial

The [combined ROM experiment](../work/juniper-integrated/index.html) uses the same timing adjustment. The `10722072` comparison includes camp scripts 852–858 and the compact MP display. The `c13edf69` image adds the tavern script and the timing adjustment. It passes the [routing checks](../work/juniper-integrated/routing.json). The camp-only and full trials each have three [Snes9x replays](../work/juniper-integrated/routes.json). Mikhail’s sampled states match across both versions. With the revised tavern pauses, Julian and Khalid now start walking 60 frames earlier in the test recording. The old schedule missed the forest exit. End positions and script state agree with the expected exits under the adjusted inputs. A fixed-input comparison of the intervening battles remains open. These experiments stay separate from the hardware pair.
