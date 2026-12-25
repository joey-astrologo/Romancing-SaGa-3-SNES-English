# Katarina and the end of the audience

[Controller comparison and edited names](../work/throne-katarina/evidence/index.html) · [Measurements](../work/throne-katarina/evidence/results.json) · [Ellen and Sarah](throne-sisters.md)

This private B59 trial starts with the two approved longer holds in the earlier exchanges. The new text matches Steam, including capitalization, punctuation and the lowercase continuation after “Milady...”. The source check reconstructs the 170-byte Japanese sequence at FC:CC2D and requires a single match. The four inferred glyph codes for 望, 賞, 与 and 然 apply only to this check.

| Steam row | Display |
|---|---|
| 71694 | As always, thank you, Katarina. |
| 71701 | It was your courage, Milady... |
| 71707 | that ensured our success against Godwin. |
| 71718 | And for your services, allow me to reward you. |
| 71726 | S'about time. |
| 71729 | Pause |
| 71733 | Sir Khalid! |
| 71760 | Several days later... |

The cartridge still looks up Katarina, Godwin and Khalid. Steam uses “Milady” where the Japanese speaker addresses Monika by name. The lower window uses the native wide preset to display the full reply in three lines. Flag 36 still controls the intermediate pause. This playthrough takes the branch that joins the two parts. The other branch retains its opcode and has no recorded playthrough. The reward and Khalid’s response share the original SFC stop. The gaps in “against Godwin” and “Sir Khalid” are five pixels. The time card has 76 pixels of empty space on each side.

## Controller evidence

Two Snes9x runs from power-on match for the 6,684 boss samples and all 24,851 field samples on event, map, position, activity, party, player name and random cursor. Full memory hashes can differ during translated dialogue. The test also compares the surrounding screenshots and the script path after normalizing the moved addresses.

| Default Khalid route | Japanese | English |
|---|---:|---:|
| Katarina’s reply waits for input | 73,977 | 73,978 |
| First advancing tap | 74,000 | 74,000 |
| Khalid’s reply waits for input | 74,036 | 74,038 |
| Second advancing tap | 74,200 | 74,200 |
| “Sir Khalid!” hold | 74,220–74,317 | 74,220–74,317 |
| B37 transfer | 74,459 | 74,459 |
| Time card hold begins | 74,504 | 74,506 |
| Fade begins | 74,634 | 74,634 |
| B5F | 74,656 | 74,656 |
| B6A question | 74,801 | 74,801 |
| B69 farewell | 75,106 | 75,106 |
| Loanne exterior, map 04B | 75,788 | 75,788 |

Four one-byte skips restore the 98-frame hold before the time cut. The card needs eight text blocks instead of six. Shortening its hold from 130 to 128 frames keeps the fade on the same frame. From 74,506 onward, 1,974 consecutive script samples agree after address adjustment. Four additional five-frame A presses start at 75,100, 75,300, 75,500 and 75,700. With no further input the party reaches the street. B6A and B69 still display Japanese. Their corresponding Steam entries begin at 72881 and 72851.

Twelve **assisted replays** restore the audience checkpoint, select Katarina or Khalid as player and insert I, W, Jo, WW, Luna or eight W’s. They verify every foreground pixel on the four new screens, the prior exchanges and the live name reads through the time card. These runs stop on the card. Their timing varies with name width. They do not prove a second natural hero route.

The short-name path reselects the current medium window twice. A prototype used a zero-length skip that moved the cursor outside the script on short names. The current tests check each B59 and nested B37 cursor against its script or WRAM range, with a negative test for that failure.

## Storage and reproduction

The script changes start at 55:56A2. The unchanged tail resumes at 55:582F. Its exclusive end is 55:5B6F, leaving 1,169 bytes before the reader at 55:6000. The reader’s end and table length change in place. New name records use 55:62B4–62D7 and 55:6F48–6F6B. Masks use 55:7300–767F. The new 59 bitmap entries occupy bits in 54:1AD4–1B04. No new hook is needed. Dispatch probes cover 3,072 directory entries, 229,379 cases, 1,662 existing bank 53 markers and 265 bank 55 markers. The four combinations of earlier timers have byte checks. Only BB has these controller captures.

Input SHA-256 `fd7cdcfd5870c33faebd2a1b4e204089785592e81e1292c0c8a2cd289d0a580c`. BB SHA-256 `5be3e0e50b1b844f07fc06f3b20fc9eac487ef427f07acc4b0e8113ea1fd41ce`.

```sh
python3 -B -m unittest discover -s tests -p 'test_throne*.py'
python3 -B - <<'PY'
from tools import throne_katarina as k
base = k.SOURCE.read_bytes()
image = k.build(base)
assert k.r.sha(image) == k.SHA
print(k.verify(k.ROOT / "evidence", base, image)["routing"])
PY
```

Use `k.record(root, base, image)` followed by `k.write(root, base, image)` in a fresh folder to generate both controller runs, the assisted cases, probes and gallery.
