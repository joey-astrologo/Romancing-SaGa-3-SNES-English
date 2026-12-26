# House Claudius in Pidona

[Redbud comparison](../work/pidona-house/redbud/index.html) · [Isolated Rosehip study](../work/pidona-house/paired/index.html) · [Replays](../tools/pidona_house_run.py)

The relative at the table in Thomas’s family home has six scripts with **11 distinct Steam records**. The Cumin tracker contains none of the 11. The private overlay leaves the original text in place and directs 527–52C to 2,515 bytes at 4D:B9D0–C3A2. The 497 new glyph markers use 51:AD5A–AE94. Checks cover the original Japanese bytes, Steam text, caller conditions, native cutscene, original mirrors, prior scripts, glyph bitmap and any long references near the new scripts.

| SFC event | Steam | Route |
| --- | --- | --- |
| 527 | 65321 | After the quest, the relative describes a visitor in the opposite room |
| 528 | 65341, 65348, 65356, 65358, 65368 | Ask about House Claudius, accept or decline the story, return to the original question |
| 529 | 65379, 65433 | Before and after the historical battle |
| 52A | 65487 | The same visitor for Thomas |
| 52B | 65502 | Thomas’s ordinary welcome |
| 52C | 65509 | Katarina’s ordinary welcome |

Japanese 527 uses `4A03` to address Thomas. Its counterpart 52A does not. The English remaster uses the same words in both records without mentioning Thomas, so neither English speech needs a live-name reader. Steam 65433 retains the awkward clause “The easiest place to lay blame were Clemens's policies sanctioning their religion.” The Japanese text describes his ban on their activities. English *sanctioning* could be read as approving those activities. This is an editorial question for later review. All English letters, punctuation and pauses between sections of the history follow Steam. Line wraps and page clears fit the native windows.

## Controller and assisted routes

Katarina and Tatyana visit from power-on by ferry and reach the table on map 2E8. This ordinary walk exercises 527 and 52C. The six other replays begin from each cartridge’s own frame 29232 checkpoint and change only the specified quest bytes before speaking. They keep Katarina’s sprite. The assisted paths establish the scripts, choices and effects, without establishing Thomas’s natural movement through the house.

| Visit | Starting changes in 7E WRAM, hex | Result |
| --- | --- | --- |
| Ordinary | None | 52C, back at 29406 |
| Visitor | F483=0A, F4C5=08 | 527 sets F48D to 01, back at 29576 |
| Thomas’s visitor | F483=0C, F4C5=08 | 52A sets F48D to 01, back at 29576 |
| Thomas’s welcome | F483=0C, F4C5=08, F4D8=F0 | 52B, back at 29406 |
| Completed | F483=0A, F4C5=08, F48D=0A | 52C, keeps F48D, back at 29406 |
| Decline | F483=0C | Down then A, skip 529, back at 30186 |
| Listen | F483=0C | A selects 529, back at 35606 |

The two visitor advances move from 29400 to 29412 and 29406 respectively in English. Without that small input change the quest flag sets early while the second page is printing. In the verified pairs all 39,258 samples per side match for map, position, control, game timer, party/flags, funds and RNG. The pixel checks cover 28 English frames including both red menu highlights. A failed earlier draft appended the common final line to the last row of the story. A page clear after the return from 529 prevents that join. Both branches test the full closing speech.

## Historical battle

The original 20-byte sequence at FB:6584–6597 stays intact in the translated text between the two halves. It calls an automatic battle. Its Japanese army captions are separate from 529 and remain unchanged.

The remaster has five pauses before the battle and six after. The Japanese script has six and five. The trial gives the final English page before the transition more time. Both recordings press A on 30551 and 30860, with an extra 30700 tap in Japanese. Neither tape presses a button in the historical scene. All 3,108 video frames match from 30883 through 33990. The only upper WRAM difference during that span occurs on a black loading frame at 30955. Both sides are midway through filling consecutive words with `2852` instead of `0852`. The Japanese build has filled one additional word at 7F:0F6A. The difference clears the next frame.

**Playback depends on reading speed.** Before calibration, a shared press at 30540 changed placements in the reenactment and returned to the table 300 frames earlier on the English run. Moving that tap to 30546 matched CPU state briefly but left different audio processor state in Snes9x and a 76-frame difference. Both runs showed Ludwig fleeing. The selected 30551 schedule matched both states. See the retained exploratory recordings in `work/pidona-house/new0`, `new1`, `timed0` and `timed1`. This establishes a matched schedule only. No timing patch, army instructions, flags or RNG changes were added to the cartridge.

## Cartridge checks

| Parent | House study |
| --- | --- |
| Rosehip `559cf439` | `0fff885da565899a0aee8e06efa92779a74db7016adb683bc988fe214963751c` |
| Redbud `27adfede` | `5ae28cc38bebd210b2d604b6502822d455fc278eb71b212ff0ae23461c41768c` |

The Redbud follow-up verifies the bytes replaced by every edit, checks the combined 1,828 markers in bank 4D and repeats the visits against a fresh Redbud control. Each translated image has 74,184 focused Mesen checks. The two paired studies have identical field traces and matching English captures.

Thomas’s original Cumin tape reaches a different battle before Pidona on the Rosehip parent without the household edits. The earlier change is isolated to the Lotus-era reader dispatch at 5D:6020. The probes under `work/pidona-house/lot-minus` and `lot-only` restore or introduce the differing clock at frame 25655 by exchanging just that jump. The script overlay leaves this hook untouched. Thomas’s arrival remains a separate controller regression task.

Run the preserved evidence with `python3 -B -m unittest tests.test_pidona_house`. A fresh paired recording uses an unused output directory.

```python
from tools import pidona_house_check as c, redbud
u, o = c.u, c.o
root = o.ROOT / 'fresh'
base = redbud.read()
image = o.rebase(base)
for key in u.ALL:
    u.record(root, base, False, key)
    u.record(root, image, True, key)
print(c.verify(root, control=base, image=image))
(root / 'index.html').write_text(c.gallery(root, 'Redbud'))
```
