# Dialogue timing and address checks

Run `python3 -B -m tools.dialogue_timing` after preparing the local database. The [audit](../tools/dialogue_timing.py) writes [per-line measurements](../work/dialogue-timing.json) for the 98 replacements outside the pilot. Run `python3 -B -m unittest discover -s tests -p test_dialogue_timing.py` to check those measurements and the combined placement. Neither command builds a ROM or launches an emulator.

## What the counts measure

The audit decodes the Japanese instructions and walks the compiled English bytes once for each passage. It reads the original and translated waits separately. Counts cover one visit per passage. A playthrough can skip, repeat or reorder visits, so the totals do not give a running time.

| Measurement | Total |
|---|---:|
| Japanese text and newline instructions | 1,309 |
| English 16-pixel draws | 1,131 |
| English explicit newlines | 50 |
| English one-step timing skips | 232 |
| English instructions before waits | 1,413 |
| Passages that open on the first glyph | 19 |
| Passages that can follow a call | 28 |

Of the 82 passages ending at controller input alone, 56 retain their drawing schedule and 26 require one to seven additional steps. The latter add 84 steps in aggregate. The 14 timed passages and the two that use a timer followed by controller input all retain their nominal schedule through the timer. Three [reviewed waits](batch.md#longer-dialogue) account for the remaining 20 extra steps. The game waits two frames per timer unit.

| Event | Steam line | Extra steps including skips | Timer units before → after |
|---|---:|---:|---:|
| `49F` | 47074 | 2 | 32 → 31 |
| `847` | 59437 | 6 | 32 → 29 |
| `AF5` | 32449 | 12 | 32 → 26 |

The engine can miss a frame between draws. For example, the earlier Robin replay observed a gap at frame 8888 on line 79830. A change to the font hook can introduce another gap even with identical script bytes. Verify starts, pauses, closes, input response and reading time in the combined build, particularly on timed lines.

## Drawing work

The [renderer](../asm/room.asm) draws 16 scanlines for every encoded glyph, including any glyph that straddles two blocks. The audit counts 4,093 mask reads of 64 bytes each and 409,872 iterations of the inner horizontal shift loop. Each iteration shifts both mask planes. The figures omit instruction costs, transfers, interrupts, selector overhead and unrelated game activity.

Useful stress cases include `4C0` line 48595 with a six-mask block requiring 720 shift iterations, `84C` line 60434 with a six-mask block requiring 688, and `847` line 59437 with a timed block requiring 672. These measurements identify demanding blocks without predicting exact CPU cycles.

## Combining the copies

The 48 complete scripts occupy 23,982 bytes. The earlier one-script font hook assumes a single FC limit and compares the **post-fetch** pointer. All of those separate trials reused `FC:E060`. Their 98 four-byte ranges would cost 392 bytes, but copying those addresses into a shared table would alias the scripts. The earlier standalone renderer and the directory selector also both used `FA:58E0`. A 48-row directory beginning at `FA:5E20` would overlap the ride script at `FA:5E80`.

The [combined trial](../tools/multibank.py) places scripts in three banks. Its 52 directory entries cost 364 bytes, including four pilot entries. The [marker bitmap](../asm/markers.asm) instead reserves 3,072 bytes for the 24,576 script positions. Each bit refers to an actual marker byte, one byte before the cursor at the hook.

| Script pool | Occupied bytes | Remaining bytes | English markers |
|---|---:|---:|---:|
| `E1:6000–7FFF` | 7,971 | 221 | 426 |
| `ED:6000–7FFF` | 8,026 | 166 | 365 |
| `EF:6000–7FFF` | 7,985 | 207 | 340 |

The [tests](../tests/test_dialogue_timing.py) compare every bit against a second decoder. They reject missing and stray bits, reordered banks, overlapping scripts and a 16-bit exclusive end wrapping to zero. The layout checker accepts physical file offsets and returns CPU addresses. The caller must supply any reserved data ranges. Free-space detection, live ROM reads and hardware testing remain separate checks.

All six direct transfers between compiled events cross banks. `4AB` jumps to `4AC` and `54E` jumps to `554`. `852` calls `853`. Two item-grant paths in `859` jump to `85A` via the same byte pair that ordinary execution treats as a call. Test both entry modes. A call must restore the parent bank, cursor and limit, even when the retained event ID still names the callee. A jump must leave the stack depth unchanged.
