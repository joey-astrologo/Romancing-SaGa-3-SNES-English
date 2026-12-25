# Magnolia · private 8 MiB trial

[Palace comparison](../work/magnolia/bit16/index.html) · [All 42 spells](../work/magnolia/bit16/live/index.html) · [Story coverage](../work/story-map/magnolia/index.html) · [Recorded checks](../work/magnolia/bit16/results.json) · [Tests](../tests/test_magnolia.py)

Private SHA-256 `60e56b16a07fab97c5a35735ae71e30f5dbec591be8ba076c067a16c081998d8`. Keep a separate save. The earlier physical check covered aligned Rowan. The standard [4 MiB preview](preview-juniper.md) remains available.

## At the throne

Follow Khalid past the throne fight. The two automatic exchanges with Khalid and Thomas last 180 and 164 frames. Julian has 112 and 76 frames, including the extra time for his second line. [Compare those two reading speeds](../work/throne-julian/tempo/index.html). The four durations are approximately 3.00, 2.73, 1.87 and 1.27 seconds at 60 frames per second. The next manual pause begins at 73,977. The recorded button press comes at 74,000.

The [extended name test](../tools/magnolia_names.py) restores the same checkpoint and selects a player and edited name. It follows all four timers, the pause and 19 subsequent frames. The 17 assisted variations all advance at 74,001. The tightest gives 17 frames of margin with Sarah renamed to eight W’s. These checks are independent of the six full keyboard recordings. The 257 distinct Steam records in the opening tracker include 71632, 71640 and 71644. The [sisters](throne-sisters.md) and [Katarina](throne-katarina.md) are later experiments.

## The command width correction

The initial 26137bda trial passed the spell list and the palace. Six item tests then caught a register change. When the game measured FD:9A0D, the new code returned 9A03 at C2:384F. The original trace has 0003. The lower byte still gave the right width, but the upper byte is visible when a later instruction returns to 16-bit mode. The full register check stays in place.

The [corrected reader](../tools/magnolia_guard.py) tests the address with a 16-bit BIT before loading the pointer. The high half of bank FD bypasses the spell comparisons. The matching and fallback paths use separate long branches in bank 5B. Earlier variants are retained for tests, including the near match that shifted Parhelion's internal draw. The eight item recordings now match 988 reference files and 31 selected panels. A Balm recording logged a second terminal callback. The independent rerun matches the complete trace through the first stop and the original data. The item and clock recorders now ignore callbacks after requesting a stop.

The [spell matrix](sycamore-wide.md) has 116 cases, 57 casts and 114,510 actor and random-cursor samples across the 37 spells tested in three states. Squall is the normal cast. The other 41 spells use temporary assignments in Thomas’s first command position. Wind Dart and Air Slash take two more master clocks than the initial Magnolia trial at one width measurement on the same scanline. The next draw agrees. A separate [slot study](../work/magnolia_slots/proof/index.html) shows Japanese text for other positions and actors, including Julian’s naturally acquired Sunshine.

## Other checks and limits

The same cartridge exercises the two-digit minutes, all eight forest returns, menu attributes and costs, the two army battles and the palace approach. The earlier investigation of [three transient memory samples](hawthorn.md) is still open. The optional [second army report](army-sitrep.md) remains Japanese because of a troop-position change under alternate inputs. This partial build still leaves most of the story, business and parts of the interface in Japanese.

## Recheck locally

Use the archived private parent controls and the supplied Japanese source. The second command stages only the SHA-pinned expanded ROM. For new recordings use `--capture` and an unused folder under work. Retain the earlier trials for the negative tests.

```sh
python3 -B -m unittest -v tests.test_magnolia
python3 -B -m tools.magnolia --recheck work/magnolia/bit16 --stage
```
