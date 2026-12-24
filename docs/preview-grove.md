# Grove · private English preview

[ROM](../build/latest-build/RS3-English-Grove.sfc) · [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Grove.ips) · [Before and after](../work/grove-preview.html) · [Test results](../work/grove3/results.json) · [Previous build](preview-brook.md)

Open the 4 MiB ROM directly or apply the IPS once to a clean headerless Japanese Rev 1 cartridge image. Keep a separate playtest save. This is a partial translation.

## What to try

- **Choose a star and weapon.** Start with any hero. The [setup book](creation-grove.md) now shows five stars, their short descriptions, nine weapon choices and the character sheet in English. Try moving up from Sword to None and back to Martial Skill. The keyboard still opens with the original Japanese default. The default shows in English on the next page. Typed names keep the previous fixed-width rendering in the book. [Eight capital Ws](../work/grove-preview.html#names) look crowded there.
- **Fight as Julian.** Watch the [name above the commands](battle-grove.md) switch between Khalid, Julian, Ellen, Sarah and Thomas. At Ellen’s Hand Axe menu select Tomahawk, then press Up to move from [Lobo to Faye](target-grove.md). These two names are the first translated enemy targets. Other encounters can still show Japanese.
- **Start as Mikhail.** This is the quickest way to see [his full response to Monika](camp-grove.md). The English adapts the Steam wording to the SFC window and three pauses. The tested button presses all advanced on the same frames as Brook. The pauses themselves begin 14 frames later, one frame earlier and 17 frames later, so a quick tap can behave differently.

## Coverage and space

All [687 unit tests](../work/grove/full-tests.log) passed. The [replay suite](regression.md#grove-preview) checks all eight heroes, 49 event routes, 1,469 dialogue markers, 264 earlier Skills and Spells screens and 27 save reloads. Three names use temporary actor changes in Julian’s encounter. The [Katarina boss tests](battle-grove.md#victory-routes) also check her name during two assisted victories, where the weapon and skill names are still Japanese. The playable ROM keeps its original starting party and equipment. The business minigame and physical SNES and FXPak Pro play remain unverified.

The 52 relocated events include 112 complete translated passages beyond the pilot. There are 3,333 bytes left in seven script gaps, including 413 adjacent to the camp event. The separate storage check watched 22 candidate regions on Brook. Grove uses 6,678 of their 14,085 bytes. The remaining 7,407 bytes are scattered, and one startup and room route cannot establish that every map leaves them unused.

| File | SHA-256 |
| --- | --- |
| ROM | `942a4ab557bc0160935f057bf61a65001eb24cf49d0ed737d73396ee7039cb20` |
| IPS | `ad065007d3204fc87a5d79fb023f61994a12809e4e91b30d703ca1ff560789e2` |
