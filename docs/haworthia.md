# Haworthia battle speech

[Review all eight controller encounters](../work/haworthia/proof/index.html) · [Verification results](../work/haworthia/proof/results.json)

The journey to rescue Gon includes four uses each of Id Break and Aim. Both announcements now use Bold inside the original speech bubbles. The spelling comes from Steam, matched using the exact Japanese text and cartridge bytes in the local archive.

| Steam skill | Japanese | Slot | Source | Actor | Position | Left / right |
|---|---|---:|---|---|---|---|
| Id Break | イド・ブレイク | 132 | FD:2CE8 | 153D | 0910 | 40 / 41 px |
| Aim | エイミング | 113 | FD:2C2A | 154C | 1112 | 40 / 40 px |

Both preserve three blank pixels before the exclamation mark. The original punctuation routine runs once, then the renderer replaces the interior strip. The letter spacing and the extra pixel on the right of Id Break follow the current speech layout. This layer handles those party positions in events B3B, B44 and 57D.

## Replays

The isolated parent is Calendula `beecfab8`. The trial SHA-256 is `0cb0a8fff1fd94940915ed1c7f2a2ae01485f17de865f06f4a6ce994c078c47d`.

- Two power-on Snes9x recordings use the same 169,771 controller frames. Event, position, inputs, party, clock, random cursor and money agree throughout. The control field trace also matches Calendula's previous recording. The full WRAM digest differs in eight bounded intervals totaling 1,391 frames. Those intervals end by frame 163120.
- The same cold recordings traverse the old camp route. Both read the relocated event 852 from 42:0000 to 42:0D89 over frames 26172–28239. Their seven cold CPU snapshots match, including the one inside that event at 28000.
- A replay from each cartridge's own frame 153960 state reproduces that side's cold trace and supplies 11,290 paired frames. Id Break is visible for 33 frames each time. Aim is visible for 32. The verifier rebuilds each of the 260 altered frames from the control pixels and the expected letters. It checks every other frame for equality, including the targeting menus, damage and victory screens. The graphics buffer changes across 288 samples. All bank 7F digests agree.
- Four of 80 sampled CPU headers differ during the active Id Break transfers. Each is followed by a matching checkpoint. Sampled memory differences must fall within the renderer, stack and two graphics strips. A rejected delay variant first changed gameplay state at frame 160902. The regression test keeps that case reproducible.
- The separate Mesen fixtures use a battle state and explicitly supply the call arguments. Twelve previous speech cases, including Tomahawk, Cross Slash and the Robin paths, return with the same clocks, registers and graphics. Six positive tests replace only the expected strip. Id Break takes 14 extra master clocks in isolation, Aim four, with the same return scanline. Eleven negative tests exercise aliases, another owner, width, origin, event and bank. Graphics remain identical. Some rejected calls take up to 986 extra master clocks. The synthetic alias crosses one scanline. The wrong-bank probes stop at the native fallback. These are scoped tests of the measured calls.

## Cartridge scope

The modified entry is EA:0FC5. A branch at 5E:F8F0 retains the old Alarm destination. The fast filter uses 81 bytes of checked padding at ED:61B0–6200. Code and tile data occupy checked portions of 6E:5440–5600 and 6D:BE10–C12F. The builder checks prior code bytes, source slots, direct long references and event directory ranges. It leaves the field reader and active script data intact.

The shared reader keeps the previous routes for Alarm, Piercing Lightning, Cross Slash and the D411 source mask. For two candidate sources it checks the full FD address, call site, length, event, actor, origin and native width again. The filter's eight possible words include only two valid ten-byte skill starts. Nonmatching requests go back to the native renderer.

Other Japanese labels are still visible during this journey, including the Wind Dart panel, the lower Kamaitachi and Firespit labels, the Self-immolation panel and a Goblin targeting position. They use different graphics calls.

## Recheck

Run `PYTHONPATH=. python3 -B -m unittest tests.test_haworthia`. To capture a new isolated pair, use a fresh private directory and an image containing the other layers.

```python
from tools import haworthia_check as q
trial = q.h.apply(base)
q.u.record(root, base, trial)
pins = q.digests(root)
report = q.publish(root, base, trial, pins=pins)
```

Retain those two digests for `q.verify(root, base, trial, pins=pins)`. The recorder and verifier also accept a tape and screenshot list after the trial argument. They default to the Flax return controls. The comparison expects the recorded camp and rescue timings.
