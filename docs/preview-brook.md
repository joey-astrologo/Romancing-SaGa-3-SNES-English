# Brook · private English preview

[ROM](../build/latest-build/RS3-English-Brook.sfc) · [IPS](../build/latest-build/RS3-JP-v1.1-to-English-Brook.ips) · [Interactive gallery](../work/brook-preview.html) · [Results](../work/brook1/results.json) · [Previous build](preview-vale.md)

Open the 4 MiB ROM directly or apply the IPS once to a clean headerless Japanese Rev 1 image. Use a separate playtest save. The translation is still partial.

## What to try

- **Choose a protagonist.** Both [roster pages](creation-brook.md) now show English banners, the Gender field, Male and Female choices, the age suffix and both instructions. Try switching pages or declining Katarina’s confirmation. Later setup screens still need work.
- **Try Sweep.** Start as Julian. At Khalid’s first command, press Right from Khamsin to reach Long Spear, then Down for Sweep. Left from Khamsin brings up Punch. The [battle gallery](../work/battle-brook.html) includes four extra sword techniques tested by changing one battle slot in the emulator. The playable build keeps the original starting skills. Khalid’s default name in the actor header is still Japanese. The game draws the exclamation mark separately, so a short announcement can have a wide gap before it.
- **Visit the camp.** Mikhail reaches the exchange quickest. Monika reports Godwin’s plot. Mikhail’s question stays visible when Monika describes her escort. The [camp comparisons](../work/camp-brook-review.html) show the three rows of his reply that remain Japanese. The warning keeps the original SFC input sequence. All four tested controller routes advance at the same time as Vale.

## What the checks cover

The [automated checks](regression.md#brook-preview) include 31 roster comparisons, 1,323 combat samples across ten actions and 264 earlier Skills and Spells screens. The battle tests cover the observed command positions, costs and announcements. Other party configurations and physical SNES and FXPak Pro play remain unverified.

Two early castle screenshots showed the final letters of “again” one frame later than expected. All three [instrumented repeats](regression.md#short-castle-pause) passed both video memory and screen checks. The original discrepancy remains unexplained.

The 52 relocated events now include 111 complete translated passages beyond the pilot, plus the final question in line 60876. There are 3,534 bytes left across the script pools. The extended memory check covers 24 other regions on one startup and room route. Brook allocates 6,771 bytes there and leaves 14,436 bytes across those regions. This count includes earlier reclaimed space. It cannot be added to Vale’s savings.

| File | SHA-256 |
| --- | --- |
| ROM | `5ed604ec14a02613131edd0c43db96e622522acb6d91c7b19f13bade1409e2c9` |
| IPS | `9af88dad202cde0e49dc13952e28e8aca1d4822869e2376a5b8e34e4e4d8a258` |
