# Vale · private English preview

[ROM](../build/latest-build/RS3-English-Vale.sfc) · [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Vale.ips) · [Compare screenshots](../work/vale-preview.html) · [Test results](../work/vale2/results.json) · [Previous build](preview-ridge.md)

Open the 4 MiB ROM directly or apply the IPS once to a clean headerless Japanese Rev 1 image. Use a separate playtest save. This is a partial translation.

## What to try

- **Choose a protagonist.** Both [rosters](creation-vale.md) now show English names and occupations. Try Monika to see the longest title or choose No on Katarina’s profile to return to the first page. The headings, age suffix, sex choices and instructions remain in Japanese.
- **Check the Skills menu.** Vale adds 16 martial arts, 29 wards and four special skills. Together with previous builds, the menu covers 176 skills and 42 spells. All 145 entries with descriptions in the original SFC table now have English help. The game still clears the panel for entries without help. Battle announcements use separate text.
- **Watch Monika’s introduction.** Start with Mikhail for the quickest route. Monika describes the party that escorted her from Sinon. The game still looks up the place name. The question above the new window remains Japanese. The [four controller routes](../work/camp-vale-review.html) cover Mikhail, Khalid and two button timings for Julian.

## Test scope

The [seven Skills lists](../work/tech-final.html) temporarily give Khalid eight selections per page in emulator memory. The playable build keeps his usual skills. An extra mark beside 4 WP appears on the forced Everfrost Crystal page in both versions, similar to the [Power Slash case](preview-ridge.md#known-limits). We have yet to reproduce that issue in regular play. The [mapping notes](tech-final.md) explain why some apparent placeholders remain unchanged.

The [shared graphics reader](skill-strips.md#vale-layout) keeps the earlier lettering and releases 15,393 bytes after the new entries and startup reservations. The separate script pools have 3,652 bytes left across seven gaps. The 52 relocated events now contain 110 translated passages beyond the pilot. The [expanded event directory](event-direct.md) remains experimental. Physical SNES and FXPak Pro testing is still open.

| File | SHA-256 |
| --- | --- |
| ROM | `381ac2dc34062c5226988eacc4999bf2d47b5b94b13fb538f81afb4e372bbd5f` |
| IPS | `e4d5186a614f446e3b85aca524f10e09c1faa7d3fb5f65faeb68dbf517175097` |
