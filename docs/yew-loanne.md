# Khalid enters Loanne Palace

[Side-by-side screenshots](../work/yew-loanne/evidence/index.html) · [Frame checks and name widths](../work/yew-loanne/evidence/results.json)

This private trial translates event `860` on Yew. It leaves `85D` in Japanese. The party fights through the streets and the palace entrance, meets Katarina and regains control inside on map `04C`.

## Which conversation

The route enters `860` on map `050`. Eight of the nine Japanese speeches also occur in event `414`. Mikhail's question to Katarina matches only `860`, and the replay confirms the dispatch. The parallel script stays untouched.

The [builder](../tools/yew_loanne.py) re-encodes the Japanese cells and checks their positions against the SFC script. It compares the English rows to Steam after resolving the names and reflowing the lines. Record 62191 contains the final pause.

| Steam line | Text on the default route |
|---|---|
| 62130 | Milord! |
| 62138 | Katarina! Are you all right!? |
| 62144 | Yes, Sire... Who's...? |
| 62150 | Ah, him? |
| 62154 | He's the one and only Tornado. |
| 62160 | I'm Khalid. Pleased to meet you. |
| 62168 | It's an honor. Glad to have you on our side. |
| 62175 | Baron Godwin is most likely in the throne room! |
| 62187 | Let's finish this! |

Steam's greeting omits the Japanese name call for Mikhail. The reader keeps live calls for Katarina, Khalid, Baron and Godwin. It puts the title before the surname as Steam does. The final exclamation keeps the original indented presentation. Seven spaces advance 28 pixels to center an 88-pixel sentence in a 144-pixel window.

## Two runs from power-on

Both Snes9x runs use Khalid's default name and identical controller inputs through the army battles, Loanne and the palace. Neither run loads a checkpoint or writes to game memory. The approach begins at frame 51,629 on map `04B`. Repeated attacks take the party through five battle returns. The original and translated recordings have identical earlier event and battle traces. All 11,510 whole-WRAM hashes from the approach up to event entry match.

| Frame | Observation in both recordings |
|---|---|
| 54,139 | Street battle returns through `B45` |
| 54,522 | Enter map `050` at (224, 616) |
| 57,164, 58,543, 59,934, 61,433 | Four further `B45` returns |
| 63,139 | Begin `860` at (224, 448) |
| 63,157 | Enter map `04C` |
| 63,312 | Enter the nested `B4A` routine |
| 63,407 | Timed greeting reaches `2B 40` |
| 65,263 | Party call `B38` |
| 65,484 | Idle in `B49` at (248, 424) |

The first trial reached the greeting timer six frames early and the party call one frame early. That changed the party digest on four frames. The checked script adds six native `46` commands before the timer and one before the party call. These consume dispatches without drawing or polling the controller.

The eight English waits start between three frames earlier and three frames later than in Japanese. Both recordings advance on frames 63,955, 64,170, 64,385, 64,600, 64,815, 65,030, 65,245 and 65,460. Every one of the 14,402 field samples through frame 66,030 agrees on event, map, position, active flag, RNG cursor, player name and party digest (`7E:F000–F4FF`). Dialogue cursors, name buffers and rendered text can differ during the scene. The last idle screenshot matches.

## Edited names and layout

A separate **assisted** test restores the pre-scene checkpoint at frame 63,009 after the fights. Only the eight bytes of Khalid's name at `7E:F300` change. This checks variable-width rendering independently of keyboard entry.

Seventeen edits cover every width residue modulo 16, from `I` at 5 pixels through `WWWWWWWW` at 72. Each run reaches the same waits and idle position. The verifier compares the foreground pixels of all nine captures per name, including the text retained in the other window. Across these runs and the default replay it checks 162 foreground planes. Ink gaps after “Katarina!”, “I'm” and “Baron” measure five pixels. The period follows each name, and even “I'm WWWWWWWW.” uses only 96 pixels.

The evidence covers this controller schedule and the assisted edits. It does not establish dialogue timing on every possible button edge, other protagonists' entrances, subsequent events or hardware.

## Cartridge checks

The [reader](../asm/yew_loanne.asm) checks event, limit and return cursor before applying the scene's masks. Other calls retain the previous readers. The original event remains at `FC:3302–3412`. The 527-byte replacement occupies `53:4000–420E`, with code at `53:4600–4772` and table, prefix and name masks within `53:4800–4CBF`. Two jumps use checked zero padding at `54:2370` and `54:23F0`. The builder checks Yew's untouched mirror and empty bitmap and directory entries before writing. The [tests](../tests/test_yew_loanne.py) reverse the permitted edits and require an exact Yew image.

Mesen checked all 3,072 event slots and 229,379 marker probes. The 72 new block starts bring the bank's marker count to 1,358. The natural route visits each new block in order.

| Cartridge | SHA-256 |
|---|---|
| Yew | `f98767d2510cf071ef2e0f91800794ebf22fa073b79fd8ddf8cc0aac07d1e05c` |
| Loanne trial | `e4289b42266c4802fc926fc92e828a3695980a75bc772687cc22e15616636877` |

## Recheck

Run the targeted suite with the private source database, Yew inputs and assembler available. The recording test also requires the local evidence directory.

```sh
PYTHONPATH=. python3 -B -m unittest discover -s tests -p 'test_yew_loanne.py'
```

For fresh captures in a separate directory, use the project's Snes9x and Mesen setup.

```python
from tools import yew_loanne as palace

base = palace.SOURCE.read_bytes()
image = palace.build(base)
folder = palace.ROOT / "replay"
palace.replay(folder, base, image)
palace.write(folder, base, image)
```
