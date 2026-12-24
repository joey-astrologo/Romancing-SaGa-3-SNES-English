# One cartridge for the pilot and 98 more passages

[Try the indexed preview](compatibility.md) · [Review the 98 passages](../work/multibank-review.html) · [Storage and drawing counts](dialogue-timing.md) · [Replay expectations](../tests/mesen/multibank.json)

The [builder](../tools/multibank.py) starts from Japanese Rev 1, rebuilds the four-event Bold pilot in memory and adds 48 whole event copies. It keeps the original 4 MiB mapping. The 98 English passages are replacements within those copies. Other dialogue, names and choices can still appear in Japanese.

## Reproduce

Use the [local regression setup](regression.md#run-locally). The first command writes the placement and checksum to `work/multibank.json`. The second runs the two CPU probes and 49 pairs of Mesen sessions. To recheck an existing run, pass its printed directory to `python3 -m tools.multibank_check --recheck DIRECTORY`.

```sh
python3 -m tools.multibank
python3 -m tools.multibank_check --jobs 6
```

The trial ROM and IPS are checked in memory. The emulator uses disposable copies with isolated SRAM. Neither command changes the files in `build/latest-build`.

## Layout

CPU addresses are hexadecimal, with exclusive ends. Known scripts, tables, descriptions, fixed strings, the header, pilot spans and all 128 reserved font slots are excluded when checking candidate space. The script areas and new tables were consecutive FF bytes in the source. Other parts of the game may still read these addresses. Check for such reads before promoting the build.

| Purpose | Start | End | Bytes |
|---|---|---|---:|
| 15 scripts | `E1:6000` | `E1:7F23` | 7,971 |
| 17 scripts | `ED:6000` | `ED:7F5A` | 8,026 |
| 16 scripts | `EF:6000` | `EF:7F31` | 7,985 |
| English block markers | `ED:F000` | `ED:FC00` | 3,072 |
| 52 event destinations | `ED:FC00` | `ED:FD6C` | 364 |
| Font dispatch routine | `ED:FE00` | `ED:FE74` | 116 |
| First row for each group of eight IDs | `ED:FE78` | `ED:FFF8` | 384 |

The larger directory would overlap Monika's ride at `FA:5E80` if left at its original address. The 79-byte [selector](../asm/indexed.asm) consults the group index, then checks sorted rows at `ED:FC00`. The last group has a spare byte for the high byte of its word read. The Bold font uses 86 of the 128 reserved slots. The first 44 widths and masks match the playable pilot. Every stock event boundary and byte remains intact. The trial checksum is `676C` and the SHA-256 is `52fc92eada87e7d6327b180bc4206a150440cc83ad3bf85422b6cbb9a506d707`.

After a call returns, the interpreter can still hold the callee's ID. The [font hook](../asm/markers.asm) checks the bank and the address of the fetched marker. Each bit covers one byte of the three 8 KiB pools. An unset bit leaves the existing renderer in charge. A separate [decoder](../tools/dialogue_timing.py) verifies every bit against the English payloads, excluding line breaks, padding and untouched Japanese instructions.

## Replay results

- The CPU resolved all 3,072 event numbers, including 52 overrides and 3,020 original destinations. The indexed table requires 3,238 comparisons across the sweep with a maximum of four per ID.
- The [marker probe](../tests/mesen/markers.lua) exercised all 24,576 positions and 16,390 negative controls covering RAM, invalid markers and boundary addresses. Exactly 1,131 positions chose English. The scene runs also visited all 1,131 and consumed the expected letter bytes.
- The [paired checker](../tools/multibank_check.py) compared each first draw, window dimensions and slot, instruction path, wait and close. It checked the order and timing of event selections. All 98 lines started and closed on the Japanese frames with the recorded inputs. Of these, 65 reached the wait on the same frame and 33 took one to twelve frames longer. Readability still needs review, especially for the three adjusted timers.
- The earlier 29 longer lines and 16 replies after calls passed their [screen or video-memory checks](after-call-routes.md). The gallery includes 89 pairs with matched captures. Nine lines have timing only. The additional screenshots are review material. The checker does not compare every visible pixel of every scene.
- One route continues from `636` into `637`. Two extra routes force failed item grants in `859`. Both jump to `85A` without pushing a return. The normal route calls the same destination and restores its parent on frame 10602. The `852` call to `853` resumes on frame 15289. The `4AB` and `54E` jumps to `4AC` and `554` preserve stack depth. The checks cover all six direct transfers between new copies.

The castle starts during boot. Other scenes reuse a room interaction, with controlled flags, party or item state where needed. In particular, `6E6` and `A16` use a simulated post-combat result. The first row of `A16` lies above the test camera in both versions. The [rooftop check](original-map.md) confirms the moving window in its own scene. The [compatibility suite](compatibility.md) covers 19 lines on original maps and the first save slot. Other maps, natural combat routes and hardware remain open.
