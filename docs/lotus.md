# Katarina meets Mikhail and Khalid

[Before and after](../work/lotus-meeting/final/index.html) · [Edited names](../work/lotus-meeting/final/index.html#live) · [Throne fight](../work/lotus-meeting/final/index.html#throne) · [Measurements](../work/lotus-meeting/final/results.json)

Lotus adds eight Steam records in event 414 to [Lilac](lilac.md). The private trial now covers 601 records across 219 scripts. The staged builds remain unchanged pending the two Sorrel layout decisions.

## The source and the windows

This version of the reunion follows Katarina’s escape with the hidden key. It differs from Khalid’s event 860. The Japanese bytes of each Steam speech occur once within FB0E78–FB0F4A. The English compiler checks the wording, punctuation and internal pause in 63024. Steam 63066 is a pause only. It follows both native party calls and contributes no translated record.

| Steam record | Content | Original wait | English wait |
|---|---|---|---|
| 63000 | Milord!! | Continues into 63013 | Same |
| 63013 | Mikhail uses the live name | 18,693 | 18,695 |
| 63019 | Katarina answers | 18,883 | 18,880 |
| 63024 | Introducing Tornado | 19,030 and 19,184 | 19,028 and 19,189 |
| 63032 | Khalid | 19,342 | 19,342 |
| 63039 | Katarina welcomes him | 19,489 | 19,492 |
| 63046 | Baron Godwin | 19,657 | 19,655 |
| 63060 | Let’s finish this! | 19,818 | 19,818 |

The times are the first frames waiting for A on the default route. The two speakers have separate windows. The lower window clears before 63039 and 63046. A 143-pixel final line filled the ninth cell and scrolled the title away in the [rejected trial](../work/lotus-meeting/test1/t19760.png). The final three rows use 126, 122 and 127 pixels. The last reply is centered with 28 pixels of space on each side. The original movement and the two party calls retain their start times.

## Cartridge and tests

The 532-byte script occupies 53:9018–922B. The marker test for the Dill range now uses the existing Fennel reader at 67:A220 to handle the keyboard template. The event-number miss at 67:E086 routes through 67:E0FC to the 414 guard at 67:E190. It reuses Oregano’s length, first and last glyph pair and cursor checks. The fallback on failed validation stays at 67:E0A8. The default uses member zero. Edited names use the eight-byte player field. The two title and surname commands run in English order. Mesen confirms the single changed selector among 3,072 and 81 new starts across 229,379 marker probes.

* Seven paired Snes9x recordings cover 30,385 frames per image and 63 English lettering checks. The normal walk starts at power-on. Faster reading and a ten-second hold use the unmodified hallway checkpoint. Four assisted pairs replace only the eight name bytes with I, Luna, Katarina or eight W’s. The typed and default versions of Katarina match exactly.
* The final wait follows B3C. On the ordinary walk the party is ready at 19,818. Waiting to press A until 20,520 keeps the last line on screen for another 600 frames. The comparison checks map, position, input, event, clock, random cursor and party at every sample. Only name rendering may differ in call depth.
* The established 34,700-frame Pidona replay uses Lilac’s inputs. All captures agree. Earlier sampled memory differences are confined to stack addresses 1F70–1F7A. Full memory agrees starting at 11,852.
* A second paired walk from power-on covers 30,977 frames per build. From frame 21,977 press A for five frames every 40 frames, substituting Down at steps 4, 5, 9 and 10 starting from zero. Katarina acts first without the stored equipment. Both walks reach B45 at 30,240 and the English victory speech at B59. The first two names on Mikhail’s list needing attention are Estoc and Snake Shot. [Fennel](fennel-rows.md) covers those on Khalid’s route.
* Two additional replays per build start just before the battle. They match their power-on traces. All 8,449 video frames and bank 7F samples match between cartridges. At 24 refreshes one to four bytes differ in 7E:2000–AFFF. The second replay reproduces the differences and retains both buffers. Their significance remains unresolved. The party at 7E:F000–F4FF, the random cursor, the battle result and the return to B59 match.

## Reproduction

The private image SHA-256 is `6f10043af49c8ada8f3ceef2806ac9cea28a440da2f111d478a9d2d5373a499f`. Run `python3 -B -m tools.lotus_check` to verify the retained recordings and rebuild the comparison. Run `python3 -B -m unittest tests.test_lotus tests.test_cumin_progress` for the focused suite. To record in a new directory, use the following commands in Python.

```python
from tools import lotus_run as run
root = run.q.ROOT / "replay"
run.record(root)
run.replay(root)
run.combat(root)
run.combat(root, details=True)
```
