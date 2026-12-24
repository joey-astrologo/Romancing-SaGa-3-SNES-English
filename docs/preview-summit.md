# Summit · private English preview

[ROM](../build/latest-build/RS3-English-Summit.sfc) · [IPS patch](../build/latest-build/RS3-JP-v1.1-to-English-Summit.ips) · [Compare screenshots](../work/summit-preview.html) · [Results](../work/summit1/results.json) · [Previous build](preview-harbor.md)

Open the ROM directly or apply the IPS once to a clean, headerless Japanese Rev 1 cartridge image. Keep separate playtest saves. This 4 MiB preview is a partial translation. Physical SNES and FXPak Pro testing remains open.

## What to try

1. **Confirm a character.** The upper-right page now displays the character’s title, Sex, M or F, Phys DEF and Mag DEF. The [profile test](creation-stats.md) covers all eight choices, an eight-letter custom name and declining confirmation. The original stat values are preserved. The lower labels, roster and earlier setup screens still need work.
2. **Inspect Skills.** The [new menu entries](tech-more.md) include 20 club techniques, 15 shortsword techniques and (Power Slash). Of these, 22 have help in the original game. They receive 39 lines of compact English help. The other 14 keep their empty help area. [Five test lists](../work/tech-more.html) temporarily equip skills on Khalid. The playable image keeps your party’s actual skills. The selected category heading and some attack announcements remain Japanese. An extra mark beside Power Slash’s 4 WP cost appears in the earlier build too.
3. **Follow the escort request.** Mikhail asks the party to escort Monika north to Podorui. The live name and destination appear together in the upper window before the previous build’s vampire reply. The [camp gallery](../work/camp-request-review.html) also shows the two earlier Japanese lines still visible during the scroll. This brings the total beyond the pilot to 108 passages in 52 relocated events. On the tested routes the last pause occurs five frames later, with the same controller advance and resume frames as Harbor.

## Coverage and limits

The new profile and skill graphics share code with the previous menus. The regression suite replays the earlier 63 technique screens, all 42 spell entries and six party switches. It checks all eight startup seeds, the ABC encounter, mixed names in save files, 49 dialogue scenarios, nine Mesen opening routes and 36 libretro cases. The [test guide](regression.md#summit-preview) explains the controller and assisted checks.

The existing script pools have 3,970 available bytes across seven gaps. Another 1,050 bytes fit directly before event 852 within that total. A [separate 8 MiB trial](event-bank.md) moved two scripts, including the Sinon tavern exchange, to a new bank. Further testing is required before switching the playable project to this layout.

| File | SHA-256 |
| --- | --- |
| ROM | `9555ba06888fe9bb929bd86f8cbfe4d70b90cb032d05844beaa29154658f3e5f` |
| IPS | `f5be43571e84d49c40c6742656f89c3c53779bb739f1dad635724a42438db644` |
