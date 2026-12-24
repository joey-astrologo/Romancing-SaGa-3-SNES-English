# Ridge · private English preview

[ROM](../build/latest-build/RS3-English-Ridge.sfc) · [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Ridge.ips) · [Compare screenshots](../work/ridge-preview.html) · [Results](../work/ridge2/results.json) · [Previous build](preview-summit.md)

Open the 4 MiB ROM directly or apply the IPS once to a clean, headerless Japanese Rev 1 image. Use separate playtest saves. This is a partial translation.

## What to try

- **Character confirmation.** All eight protagonists have English labels for Tech, Spell, Strength, Dex, Agility, Stamina, Magic, Will and Charm. The [second upload](creation-lower.md) fits the measured Mesen timing with little margin. The earlier roster and setup choices still contain Japanese.
- **Skills.** Enter any of the nine categories to see the [English detail heading](tech-heading.md). The [spear and bow lists](../work/tech-next.html) cover 35 new names. The 26 entries with help have 49 lines in English. The nine originally blank entries keep an empty help area. The tests temporarily change equipped skills. The playable ROM preserves the party's actual techniques. The [test notes](tech-next.md) cover a control rendering issue with some artificial loadouts. Battle announcements have separate text.
- **War camp.** Mikhail explains why he is leaving for Loanne and asks Monika to stay away. His last two lines now scroll into the escort request in English. The [camp comparisons](../work/camp-north-review.html) cover four routes. The second input pause starts 12 frames later with default names and 17 later with an eight-byte test name. The tested advance and resume frames match Summit. The [timing notes](camp-north.md) explain the shorter automatic hold.

## Known limits

An extra mark remains beside the 4 WP cost for Power Slash in the [first slot](../work/ridge2/power/first1.png). The same mark appears in the [earlier control](../work/summit1/skills/control/39.png). A separate diagnostic moved the technique to [slot three](../work/ridge2/power/first2.png) and [slot four](../work/ridge2/power/first4.png), where the mark was absent. Repeating the same skill eight times produced inconsistent icons and costs. Those are assisted loadouts. The cause and normal availability still need investigation.

The 52 relocated events contain 109 translated passages beyond the pilot. The script pools have 3,726 free bytes in seven gaps. The [expanded event directory](event-direct.md) and [shared menu graphics](skill-strips.md) are separate experiments. Neither changes this build. Physical SNES and FXPak Pro testing remains open.

| File | SHA-256 |
| --- | --- |
| ROM | `2e9a7ff73490431111af48443bb2162258f148595a970a56b94e6aa726cb88ba` |
| IPS | `f2bfac7c6733f96f90f9e61369556f4b166df91ca0db0309ba11a9d103849410` |
