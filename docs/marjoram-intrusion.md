# The chancellor returns

[Open the comparison gallery](../work/marjoram-intrusion/standalone/index.html). The two columns are Snes9x captures from power-on on Katarina’s route. Choosing **Wait for the outcome.** in 401 leads to 40D. Preparing instead returns inside 401 and leaves the arrest for later. This study follows the immediate arrest to the cell, the rescue and the city gate. It does not assert coverage of every way to reach 40D after preparing.

## Matching the exchange

The [builder](../tools/marjoram_intrusion.py) reads all 13 Steam records under `rebell0`. It reconstructs each Japanese match against the original script, checks the English words, punctuation and pauses, and reflows the lines within the speaker’s original box. It resolves the single-byte pause by the surrounding movement commands. The Japanese comparison accounts for four explicit breaks that the cartridge omits across 62630, 62652 and 62715. The table uses original file offsets.

| Steam | Start | Evidence |
| --- | --- | --- |
| 62588 | 3B0A68 | Opening question. The guard moves before the next speech. |
| 62595 | 3B0A7E | Live Katarina and Monika |
| 62617 | 3B0AAD | Live Mikhail. The English reply has one more pause. |
| 62630 | 3B0ADC | Live Mikhail and Godwin. Steam uses the surname once. |
| 62652 | 3B0B0E | Steam drops Katarina’s self-reference and combines two pieces. |
| 62673 | 3B0B50 | The challenge appears above the guards. |
| 62684 | 3B0B7B | The game holds the challenge after the guards move. No new text. |
| 62688 | 3B0B7D | Steam drops Monika and Katarina’s names and splits the question. |
| 62701 | 3B0B93 | Steam uses Milady in place of Monika. |
| 62715 | 3B0BBE | Steam uses “her weapons” in place of Katarina’s name. |
| 62738 | 3B0C12 | Katarina objects to the search. |
| 62742 | 3B0C1D | Existing English apology, copied with both timing skips |
| 62749 | 3B0C2B | Order to take Katarina to a cell |

This adds 11 spoken records. The script retains the five explicit English name tokens out of eleven original Japanese substitutions. The default path executes all five native `4A` commands. The original name-selection command `4F 5C` selects the player’s typed spelling for the first and uses the existing 842 variable renderer. The other four still run the original substitutions. The [new name handler](../asm/marjoram_intrusion.asm) checks the event, saved end, return address, length and both ends of each default spelling.

## What was tested

The private standalone test used Fennel `e7474956ecb4d4b57fc16c3175906c1c7c62510bf5c813fc500f00d174563317`. The 40D image is `3018e9fe1ee1c98882b5453873dac551b305d9bf741cedff9a3a21c8d39a91f1`.

* The gallery includes 18 baseline and 19 English dialogue pictures. The Steam script has 18 explicit pauses. Its first question stays visible while the guards move. The SFC may ask for another button press when switching speakers. Depending on whether the guards finish moving first, the lower reply can coexist with the upper challenge. Both layouts are illustrated.
* Six English recordings check the entire white lettering plane on 114 screens. The test covers 354 rows including the ones that remain after scrolling and 30 preceding word gaps of five pixels. The narrow boxes use at most eight 16-pixel blocks per line and the wide ones at most thirteen, leaving room before automatic wrap.
* The tuned normal recordings enter 40D at tick 9,275. The confiscation changes inventory at 10,738, the rescue starts at 11,122, and B59 starts at 11,824. The party including its timer and all 18 later pictures match the control. With the original rapid taps, inventory changes at 10,827. The timer, cell and first rescue pictures differ. All 16 later pictures and the party excluding the timer match. With two seconds between presses, inventory changes at 12,297. That test stops in the cell and makes no claim about the subsequent walk.
* The normal, unchanged and slow routes use only controller input. Three assisted name tests temporarily write I, Li or eight W’s into the player slot from 9,401 through 9,799. Every name appears with its period. These tests exercise the live reader independently of character creation.
* Choosing to prepare instead gives identical traces for all 6,015 recorded ticks through 9,414, matching both screen captures and returning at FA:58D5.
* The [storage test](../tools/marjoram_intrusion_gear.py) samples both sides of the actual `4F 26` command on four more replays. Each sample checks the party size, eight equipped items, 64 bag bytes and all 256 storage counts. The ordinary case uses controller input only. Two assisted recordings seed the protected-equipment fixture just before seizure. Equipped 70 and 71 stay on, three bag copies of 70 move into storage and 14 caps at 99. Both comparisons match in all 329 bytes before and after and in the cell picture.

## Long controller replay

The separate [Myules and Pidona check](../tools/marjoram_intrusion_town.py) joins 40D to the early 400 trial `9d2c6468cc2e8ceb2d633aa72675198c80d8b3634332bed4809942ea5cdfa70e`, yielding `cbf3b20748964fcebd441393a4f4c78cf79e7bb91211603d0f25d7eb0f619ba7`. Its control is Fennel. The shorter controller test alone did not predict the roaming girl’s position. An exploratory t11,500 checkpoint, with the same CPU registers, recovered the encounter after substituting only the control’s sound state. Substituting WRAM alone failed. Those diagnostic runs are excluded from the proof.

The final two walks start at power-on with no writes or restored states. The earlier 842 and 400 presses follow Fennel’s town schedule. Relative to the short 40D schedule the two challenge presses move from 10,014 and 10,049 to 10,020 and 10,059. The controller also taps during the guard’s movement at 10,466 and moves a single 412 press one tick later to 11,790. All four use the same four-tick duration. This changes the playback schedule only.

Both walks finish at 34,700. All 25,380 sampled event IDs and party hashes from 9,320 agree. The position samples differ at 10,039–10,051 while the guards move. Script cursors match from 11,815. The nine CPU and sound snapshots, beginning at 11,824 and including the Tatyana contact at 19,651, match. All 12 later pictures match through the inn. The two full WRAM images still differ. For 22,667 consecutive samples from 12,033 onward, the differences are confined to the explicitly logged ranges 0161–016E, 1930–193B and D502–D505. These contain residual display records and text-related addresses. The test records a full hash and the excluded bytes independently. This comparison covers Snes9x on this tape only.

## Storage and reproduction

The slot changes from 42:6F82–71B3 to 53:C300–C9B2, with exclusive ends. The former script remains byte-identical and its six markers are cleared. The new event has 319 markers, a net increase of 313. The marker map continues from 67:A740 to A8DF, and 67:A206 selects the new upper bound at 67:A506. The 842 and 400 limits remain intact. The later fallback at 67:A3A9 jumps to 67:CB20. The name table and masks stay below 67:D500. The builder checks the existing slot and bytes, ROM mirrors, marker ownership and other event directory entries. A long-address scan allows only the pinned stock byte sequences in Japanese events 00F, 0F0 and 0F1 and data near 15F7F0, plus their mirrors. The scan does not exclude every possible indirect reference.

From the project root, run `python3 -B -m unittest tests.test_marjoram_intrusion`. The following example captures into a fresh working directory without replacing the original study.

```python
from tools import marjoram_intrusion as m, marjoram_intrusion_gear as g
from tools import marjoram_intrusion_town as t

base = m.f.read()
trial = m.apply(base)
root = m.ROOT / "repeat"
m.record(root, base, trial)
m.verify(root, base, trial)
m.gallery(root)
g.record(root / "gear", base, trial)
g.verify(root / "gear")

joined = m.apply((m.r.WORK / "marjoram/second/test.sfc").read_bytes())
t.record(root / "town", base, joined)
t.verify(root / "town")
```
