# Birch · private English preview

**Historical reference only.** Please skip this build for play and hardware testing. The [Rowan audit](rowan-recovery.md) found conflicts with native graphics and battle data.

[Playable ROM](../build/latest-build/RS3-English-Birch.sfc) · [IPS patch](../build/latest-build/RS3-JP-v1.1-to-English-Birch.ips) · [Interactive gallery](../work/birch-preview.html) · [Camp reader](../work/birch-camp.html) · [Replay results](../work/birch2/results.json) · [Previous build](preview-willow.md)

Open the 4 MiB ROM directly in your emulator or apply the IPS once to a clean, headerless Japanese Rev 1 image. Keep playtest saves separate. This is a partial translation.

## Try the war camp

Choose Mikhail and press Start to keep his default name. Advance through the conversation about Count Leonid until Monika agrees to go. The [new warning](camp-birch.md) uses two pauses, including the final instruction to prepare for departure. The Steam version includes a longer joke about sunlight. We shortened it to preserve the SFC timing.

The [camp reader](../work/birch-camp.html) follows one controller run in 31 screenshots. Use **New warning** to jump to screen 19. The [name comparisons](../work/camp-birch-review.html) include both edited-name cases and delayed input. A few earlier lines still have wide spaces around Monika’s name, particularly screen 13.

## Compare the battles

- [Five full attack names](action-birch.md) now fit in wider panels. Mirage Blade stays on the right. The other four stay on the left. The same Bold font runs throughout.
- [Victory messages](reward-birch.md) support MP increases, Fish Scale and the singular form of aurum. We exercised these cases with controlled display inputs. The two assisted fights actually gave WP increases, Dragon Scale and 76 aurums.
- [Replay checks](regression.md#birch-preview) compare the new build with Willow and the Japanese game. These include the full forest routes, two assisted battles and save compatibility across three cores. Other formations, high-resolution business screens and physical hardware still need testing.

The 52 relocated events contain 116 translated passages beyond the pilot and 1,600 English markers. There are 2,855 bytes in six script gaps, including 959 adjacent to the camp. A separate [8 MiB experiment](birch-expansion.md) moves two pools and 32 events. It remains outside the playable ROM and IPS.

| File | SHA-256 |
| --- | --- |
| ROM | `256dba80616d44a6b465fab1bed3f142adfc8940486c33a375714dbcb8834a63` |
| IPS | `ace8bf2931ab6f9b81b02dbd219f202e92df06d8086eabb8b8411fa2ae199ea4` |
