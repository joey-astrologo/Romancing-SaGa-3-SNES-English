# Julian’s plans in Loanne

[Compare the pub conversations](../work/chervil-julian/retimed/index.html) · [Replay results](../work/chervil-julian/retimed/results.json)

The private cartridge follows [Khalid and Ellen’s visit](chervil-scene.md). The tested parent is `fd6f4e9c1920095dd62f20ade88b24212072bfd50964f02d357f897308994ed9`. The addition produces `0142fb1042710760523687197788f8792c1fb25f6facfd5a5b8fe4225f92cb7d`. The alternative rolling layout for Ellen also builds with these allocations, producing `e57b211f7bc06eca40c136e8cbbac9695fafaa852ce4e807633859f5f180bcb7`. The full emulator comparisons use the clearing layout.

## What the player sees

Ellen joins Khalid. He heads down the right side of the table and turns to face Julian. Julian tells him about the Princess Guard. Khalid says he is heading north and asks Julian to keep Monika safe. Julian wishes him well and walks away. The two original three-row windows stay in place.

| Steam record | Label | Japanese text begins | Speaker | English stops |
| --- | --- | --- | --- | ---: |
| 50639 | ljul000 | FB:3390 | Julian | 1 |
| 50459 | ljulh00 | FB:322B | Khalid | 2 |
| 50472 | ljulh00 | FB:324F | Julian | 1 |

The Japanese half of each record re-encodes to the exact source bytes. Steam omits the initial address to the party leader and its separate pause in 50639. The proof follows Steam, preserving the closing live player name in 50472. The English wording and punctuation match all three records, allowing new line breaks.

The first speech uses live slot FB, “Princess Guard”, and slot 06, “Monika”. The title’s original three double-byte characters draw the first three blocks. The remaining 34 pixels of the 82-pixel title use ordinary proportional blocks. Both Monika mentions keep five pixels of space before the name. The longest row is 127 pixels. The final name occupies a line of its own and the period follows with a single empty pixel. All seven keyboard probes fit, including a typed “Khalid”, one narrow I and eight wide W’s.

## Playback and branches

The power-on replay agrees with the parent on 54 screenshots, checkpoints and logs. The pub continuation reloads each cartridge’s own audience checkpoint at tick 71902. The walk matches the earlier route through tick 79443. Controller frames count from one. Hold down from 79400 through 79444, left from 79445 through 79455 and press A at 79465. Both recordings advance at 79765, 79915, 80065 and 80215. Japanese also advances at 79615 for the greeting. Every A press lasts three frames.

Event 488 selects 48C at tick 79468. The native 04 91 call enters 491 on the next tick. After returning to 48C the current event ID still reads 491. The name guards distinguish these contexts by stack depth, bank, script limit and return address.

The paired route keeps the same position, event identity, activity flag, RNG sample and digest of F000–F4FF at every tick. Control returns at 80293 on the normal route and 80668 on the delayed one. Both final pictures match on each of these two schedules and on all seven keyboard probes. The flag at F482 changes from 1A to 2A and F4AA changes from 70 to 74. The only other changed bytes in these snapshots are the game clock. Both party members remain.

Three extra tests temporarily change the lead flags for seven frames. They restore them inside the shared speech. The party still contains Khalid and Ellen. These are caller checks, without a separate playthrough for each hero.

| Caller | Branch | Result | Return tick |
| --- | --- | --- | ---: |
| 489 | Thomas | Opens a lower box | 80724 |
| 48A | Sarah | Scrolls the shared window, then calls 48B | 80441 |
| 48D | Ellen | Scrolls the shared window, then calls 48E | 80670 |

Their follow-up speeches remain Japanese. Sarah and Ellen retain one translated row above the Japanese question until the next scroll. The final Thomas and Sarah pictures differ by 45 and four pixels respectively, confined to the fire and shelf decorations. Gameplay comparisons still match. The only other native 04 91 pair belongs to B15’s 48 00 instruction.

## Guards and tests

The two slots use 53:A6C0–A70F and 53:A71A–A7AF. There are 39 additional markers in 5D:1258–127F. Mesen checks all 3,072 slots and 229,379 routing bytes. The reader, mask table and masks fit within 6A:2530–2F4F. Both ROM storage areas must still match their original mirrors. The builder also checks existing slots, direct long references and the precise code at each shared guard.

The first depth-two prototype took six extra master clocks when the ferry reader rejected a name. The corrected path loads D51B with long addressing and sets Y directly for the ferry. The old 4DD path enters its reader in 16-bit mode and skips a redundant register-width switch. Seven ferry entry checks, 3,080 nested checks and 6,148 first-depth checks retain their return address, registers, flags, stack pointer and master clocks. Five new calls reach their intended renderers. Twenty-seven malformed inputs fall back.

The first-depth prefilter can enter a longer rejection path on 15 synthetic IDs. These tests start directly at the local continuation. Thirteen have no active bank 53 slot on the parent. The earlier guard at 67:A380 already handles 400, and 491 is the new shared event. All 15 preserve the fallback address and CPU state. The builder rejects additional active slots that would share the filter. The comparisons cover these local continuations and the recorded playthrough, without claiming exhaustive gameplay coverage of every earlier scene.

Run `python3 -B -m unittest tests.test_chervil_julian tests.test_chervil_scene` for source matching, layout, corruption tests and replay verification. For new recordings, use an unused folder with the prior Chervil scene evidence present.

```python
from tools import chervil_julian_check as j

base = j.q.c.build(j.q.c.c.read())
trial = j.q.build(base)
folder = j.q.ROOT / 'fresh'
j.record(folder, base, trial)
report = j.verify(folder, base, trial)
j.gallery(folder, report)
```

The paired continuation contains 152 pictures. The verifier compares the full text ink against the bold font in 66 windows, including inactive text.
