# Nora and Cain in Pidona

[Workshop comparisons](../work/pidona-workshop/final/index.html) · [Spear story](../work/pidona-workshop/final/index.html#legend) · [Choices](../work/pidona-workshop/final/index.html#choice) · [Assisted variants](../work/pidona-workshop/final/index.html#voices)

This private study started at about 04:55 UTC on 26 December. The first natural recruit worked by 05:03. Both language runs, all speaker checks and the independent Primrose comparison passed by 05:11. The proposed gain over the Cumin ledger is **29 nonempty Steam records in four additional events**. This report does not mark them accepted. Steam 64181 is only a disabled line break.

| Event | Steam IDs | Start | Exclusive limit |
|---|---|---|---|
| 505 | 63884, 63893, 63902, 63915, 63934, 63939, 63992, 64003, 64069, 64080, 64099, 64120, 64124 | 55:BF78 | 55:CC4A |
| 506 | 64139, 64154, 64157, 64161, 64183, 64202 | 55:B900 | 55:BC29 |
| 507 | 64233, 64244, 64253, 64259, 64267 | 55:D708 | 55:D962 |
| 508 | 64293, 64304, 64313, 64321, 64329 | 55:D968 | 55:DBF2 |

The parent is Kalmia `9f2c09d4a2954c0150f2f3cdf8c0062bf2648e493b8f835f59480d840ec47155`. The result is `cc177ac2af411bb903fcd291353d381e62f3cdb00a29761f201617a4a0f0d59f`. The public builds and tracker stay separate.

## What the controller proves

Katarina and Tatyana take the ferry, leave the dock heading north, and turn west below the palace. The workshop door opens on map 306 at frame 27201. Descending the stairs starts 505 at 27829, then enters 307 at 27847. Helping Nora takes 506 into the stock 509 recruitment code. Both versions return control on frame 32706 with three people including slot 19 at F100, 2,100 aurums, and the same random counter. A separate controller replay from the choice selects “Stand back and watch.” Both versions leave the party at two and set the low nibble at F48E to 3. The subsequent timed remark in 50A remains Japanese in this pair.

- The 12 pairs cover 70,680 frames per image. The verifier compares map, coordinates, event activity, random counter, game clock, funds and the entire F000–F4FF digest on every frame. It also checks pre-entry state, the exact ending tick, every new marker and pause, and 97 complete screens against composed Bold ink including lingering replies and both choice colors.
- Seven assisted comparisons change only A9’s voice at F4BE in a saved state. They test the four player remarks in all eight roles, including the distinct Sarah, Ellen, Katarina and Monika workshop lines. The character on the map stays Katarina.
- Two more assisted comparisons set the high nibble of F48D or F48F to A immediately before the existing 46 or 4A test. They verify 507 and 508, including Jackal’s different fate. The cartridge uses the available sprite on the map. These runs do not demonstrate acquiring Herman or Black naturally. Each returns control at 33028.
- Steam’s extra pages in 64003 and 64080 advance with A at 30360 and 31000. A separate controller pair waits 300 more frames starting at the former press and returns control at 33006. The first pirate line needs an extra acknowledgment after “That be Jackal the Pirate!” at 32120. The longer second sentence fits three rows. No automatic timers changed in 505–508.

## Text and final review

The compiler re-encodes Japanese, accounts for differing line breaks and three stock suffix helpers, and checks the complete Japanese and Steam data against pinned digests. The full English lines use the native role flag in place of Japanese-only suffix calls. Steam 64099 omits the name from the end of Cain’s plea. The matching Japanese is still checked and the English is kept verbatim. Steam 64003 runs to eight centered pages in place of seven. Review its busy forge backdrop, the short sixth page, the original “masterpiece...a” punctuation, and the archaic pirate voice at final polish.

The live slot 19 read remains in 63893, 64120 and 64202. The first one includes its exclamation point. Both “Help Nora.” and “The name’s Nora.” have exactly five clear pixels before the N. The depth-one bank 55 name lookup reaches a trampoline at 55:6070 only on a lookup miss. The new code checks the saved limit, return position and all three native name bytes. A mismatch restores the accumulator and flags before rejoining the old fallback. Thirty Mesen cases per cartridge check each of three name cells under ten conditions, including a B59 hit, a Robin miss, a foreign bank, and incorrect pointer, limit or name. The CPU test writes synthetic WRAM and redirects return addresses for observation. Mesen can flag those externally initialized fields as unread at boot.

The 55:D180 reader and 55:D208 masks occupy previously unclaimed mirrored space. The Kalmia high-bank bitmap changes only in four script intervals. Local skip commands retain original bytes around potential long operands C4D5, C57D, C6DD and C9D5. Existing 636 and 637 remain intact. Mesen checks 3,072 directory entries and 473,605 cursor results against the complete earlier Kalmia sweep. Exactly four entries and 986 bitmap bits differ.

## Reproduce

Run `python3 -B -m unittest tests.test_pidona_workshop`. For fresh evidence use a new folder and keep the earlier Kalmia selector captures available.

```python
from tools import pidona_workshop_check as c
w, u = c.w, c.u
root = w.ROOT / 'repeat'
base = w.parent()
trial = w.build(base)
for label, cart in [('base', base), ('trial', trial)]:
    for case in c.CASES:
        u.record(root, cart, label == 'trial', case)
    u.name_probe(root / 'names' / label, cart)
u.probes.record(root / 'route', trial)
print(c.verify(root))
(root / 'index.html').write_text(c.gallery(root))
```

For a joined study, apply `w.event(base)['edits']` with the existing guarded joiner, capture each trial case in order, then use `c.joined(folder, image)`. This compares all 12 traces through column 13 and every captured image to the standalone result. The Primrose recording passed all 97 ink checks.

## Independent 50A timing study

[Silent Snes9x comparison](../work/pidona-workshop/exit/index.html) · [Source and verifier](../tools/pidona_workshop_exit.py)

The decline branch has a single timed line, Steam 64356. This separate trial adds one provisional record and 19 marks at 55:BC38–BCA9. It leaves 505–508 as recorded above. The original Japanese and both English versions keep the same automatic dismissal. The two English scripts differ only at the first duration operand. The second delay, exit animation and movement instructions are untouched.

| Replay | First timer | Fully visible frames | Event ends | First Down accepted |
|---|---|---|---|---|
| Japanese | 2B 20 | 31261–31329 (69) | 31404 | 31405 |
| A · Steam, original hold | 2B 20 | 31272–31340 (69) | 31415 | 31416 |
| B · Steam, longer hold | 2B 70 | 31272–31500 (229) | 31575 | 31576 |

The last complete line precedes the control handoff by 75 ticks in all cases, about 1.25 seconds at 60 Hz. The English line takes 11 additional ticks to draw. B adds 160 more ticks for reading. **B is provisional** and gives the 52 characters about 3.82 seconds. A leaves 1.15 seconds. A button held 44 frames while the line is displayed does not accelerate it. Holding A through release and another 16 frames triggers no new conversation.

Controller replay starts from the workshop choice at 31150. On each image a one-frame Down pulse on the tick before release or at release is ignored. It is not carried over. A pulse on the next tick moves Katarina two ticks later, to y = 144 by the end of the step. Holding Down from 20 ticks before release through the first free frames reaches (104, 176) in all three variants. An early tap wholly within the extra reading time will not move her. All end with two party members, 2,100 aurums and the same random counter in the neutral replay. No automatic reply elsewhere changes.

The tests compare the full white glyph layer on each of 461 consecutive Snes9x frames per timing, check both timer scripts, held-button and movement probes, and repeat the full marker and selector comparison for B. To regenerate from the workshop recording, run the following in a new folder.

```python
from tools import pidona_workshop_exit as e
base = e.w.build(e.w.parent())
root = e.w.ROOT / 'exit-repeat'
e.capture(root, base)
print(e.verify(root))
(root / 'index.html').write_text(e.gallery(root))
```
