# Cedar · private English preview

[Playable ROM](../build/latest-build/RS3-English-Cedar.sfc) · [IPS patch](../build/latest-build/RS3-JP-v1.1-to-English-Cedar.ips) · [Interactive gallery](../work/cedar-preview.html) · [Replay results](../work/cedar1/results.json) · [Previous build](preview-grove.md)

Open the 4 MiB ROM directly. If using the IPS, apply it once to a clean headerless Japanese Rev 1 image. Keep a separate playtest save. This is a partial translation.

## What to try

- **Start a new game.** All eight [keyboard defaults](creation-cedar.md) now appear in English. Press Start to keep one. B deletes one original Japanese character at a time. A partially erased default still shows the remaining Japanese characters. Clear them all before typing an English name.
- **Try eight Ws as Sarah.** The book still uses fixed cells. M and W now leave two pixels between adjacent capitals. Compare [her setup pages and first conversation](../work/cedar-preview.html#wide) to see how the same name looks in variable-width dialogue. The [MM test](../work/cedar-preview.html#save) follows Katarina through a save and restart.
- **Start as Mikhail.** After Monika introduces her escort, Mikhail [promises a reward](camp-cedar.md). His first sentence uses the Steam wording. The rest is shortened to fit the original second pause. The final row still uses the game’s own place name for Loanne.
- **Watch Katarina fight in the [gallery](../work/cedar-preview.html#bosses).** Her [command list](battle-cedar.md) fits Dragon Scale Blade and Doppelslasher, and the [targets](target-cedar.md) show Gwayne and Abyssal Naga. These two assisted encounters give her equipment, stats and a skill just for testing. The playable ROM retains the original starting conditions. The spoken technique stays in Japanese because widening its bubble changed the damage sequence.

## Coverage and limitations

The [regression suite](regression.md#cedar-preview) covers 708 distinct unit tests, 49 event routes, 1,527 dialogue markers and 27 reloads across three emulator cores. The two boss battles match Japanese Rev 1 and Grove across all 126 action and HP records. Additional command positions, other enemy groups, business screens and physical SNES and FXPak Pro play still need coverage.

There are 113 complete translated passages beyond the pilot among 52 relocated events. The seven script gaps hold 3,123 bytes, including just 203 before the camp event. Separately, the storage check watched 18 candidate regions on Grove. Cedar uses 2,380 of those 6,923 bytes. The remaining 4,543 bytes are scattered and need further checks on other maps.

| File | SHA-256 |
| --- | --- |
| ROM | `42d6ff46c06e8547ed7eca6fe160a62b5d26240d655e9cc1d2711ba044a53a1c` |
| IPS | `1a30e1a24e50382cdb8363e22fa677facabf30dab1a0f499aed5bf6cd6b291c0` |
