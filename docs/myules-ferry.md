# From Myules to Pidona

[Redwood gallery](../work/redwood/trial/ferry/index.html) · [Combined replay results](../work/redwood/trial/ferry/results.json) · [Isolated trial](../work/myules-ferry/paired/index.html)

After [Tatyana joins](myules-third.md), Katarina walks south, turns west beside the barrel and takes the lower street to the harbor. The pier serves two destinations. The controller movie follows the bartender’s lead to Pidona. A second trip from the same checkpoint reaches Zweig.

## Dialogue

| Event | Steam lines | Context |
| --- | --- | --- |
| 4C2 | 57944, 57950, 57954, 57959 | “Gonna set sail with us?” and the three choices “To Zweig.”, “To Pidona.”, “Leave.” |
| 4C5 | 58010, 58014 | Pidona only, or leave |
| 4C6 | 58025, 58029 | Zweig only, or leave |
| 4D2 | 58350 | A traveler explains where the ships go |
| 4D3 | 58364 | A local describes the girl in peculiar clothing |
| 4D4 | 58378 | A local explains that fully healed travelers can rest for free |

The Japanese invitation 乗るかい？ occurs in ten port scripts. The Myules options and branch targets identify 4C2. The other nine events retain their original scripts and directory entries. The English “Leave.” for the main ticket list sits at the end of Steam 57954. Its Japanese counterpart is in 57959, whose English cell is empty. The text check compares the whole group. Japanese bytes for へ, 港 and 泊 are resolved locally from the town scripts.

The ticket lists and the traveler keep the original 3B 00 and 3B 14 place reads. The renderer checks the caller, return address, limit, town buffer length and Japanese bytes, using the existing Steam names Pidona and Zweig. The row “for Pidona and Zweig” fills the original nine cells with the prefix and two live masks. All five gaps on that row and the two ticket lines measure five blank columns between letters.

The girl rumor in 4D3 needs four lines. The tightest three-row break takes 145 pixels in a 144-pixel window. The player reads “A girl wearing the most peculiar clothing”, then advances at Steam’s pause to see “has been roaming around town lately.” The English replay uses one additional three-frame A press at 22,660. Both versions dismiss at 22,810 and return control at 22,815. The inn explanation fits on two rows in its native wide window.

## Controls and outcomes

The two Pidona runs begin at power-on. The same controller inputs reach the third encounter at 20,139, give Tatyana the alias Souffle and reach the harbor at 22,299. Both images have identical full memory digests up to the ferryman at 23,101. The other eight comparisons use checkpoints saved just after recruitment at 21,950 on their respective cartridges.

| Test | Input or gate | Result |
| --- | --- | --- |
| Pidona | Down then A | 739 → 73C → 73D → 73F. Maps 294, 2AA, then 004 at 24,941. Control returns at 25,163. |
| Zweig | A on first choice | 737 → 73D → 73F. Maps 294, 2B6, then 0C3 at 24,935. Control returns at 25,132. |
| Leave and cancel | Down twice then A, or B | Still on map 061. Control returns at 23,499. |
| Traveler, girl rumor and inn | Separate controller walks through town | All three conversations end on the same frames as the controls. |
| Thomas and Khalid | Assisted, one temporary change to F483 low or F484 high | The original 4C4 dispatcher selects 4C5 or 4C6. Both tests select Leave. |

The greeting begins waiting three frames later in English, at 23,111. The main ticket list waits at 23,303 on both versions. The shorter lists wait at 23,291 and 23,294 respectively. The script uses one or two three-byte skips before the choice command to preserve those timings. The same control inputs select the same options. This does not establish the earliest possible tap on the greeting. The assisted checks cover the special menus and exit, leaving their story-specific voyages untested.

Both arrivals retain two party members, Souffle’s slot and character ID 25 12, and 2,100 aurums at F31A. The game sets F30E to 00 and F472 to 10 for Pidona, or F30E to 14 and F474 to 80 for Zweig. The tests check the full F000–F4FF digest on every sample. They also compare movement, RNG, activity, event IDs, 20 screens of exact Bold lettering and selection colors, and matching screenshots outside the translations. The nine routes total 37,830 frames per image.

Redwood also repeats all 17 recruitment runs. Their 51,006 sampled rows, including full memory digests, and all 195 screenshots agree with the earlier Hemlock trial.

## Storage and guards

Six scripts and terminators occupy 53:1C30–1E20. Marker bytes occupy 54:0386–03C4. Six live-name descriptors, code and masks use 5D:C000–C7FF. The 5D:8026 and 5D:80C8 jumps continue the earlier alias and friends readers only when their checks miss. A further miss retains the original fallbacks. Both storage areas must match their lower-bank sources and the original image before insertion. The scan for common long operands identifies 26 original patterns, their mirrors and seven copies of existing script bytes. Indirect reads on other paths remain possible. Mesen checks all 3,072 selectors and 229,379 dispatch samples. All 86 new markers occur in the replay suite. The totals are 2,438 in bank 53 and 391 in bank 55.

| Image | SHA-256 |
| --- | --- |
| Hemlock with recruitment | `f66b76e60b1a9513f853fb3a73389f57aa8846a6a2b2e85ec552c7464a386bbf` |
| Independent ferry trial | `1b44f39148cf4df0d205c471064db4a222e3891cbcb8a15f41c8d1d6fcf876dd` |
| Redwood before ferry | `7fa3b7783d4fe44c0b12c3c4c61d2c22285f4fd16eec39807c76198e18df4629` |
| Redwood with ferry | `dfb1523e37c92166b6f4c46e321e0d446baa5103a188fdaf30129ef04454e1e6` |

## Replay

The isolated trial uses `record(root, base, build(base))` with the local `SOURCE` and `write(root)`. The combined test accepts a separate cartridge pair. The verifier requires that applying the isolated changes to the control reproduces the entire combined image. Use a fresh directory for new recordings.

```sh
python3 -B - <<'PY'
from tools import myules_ferry as m
path = m.r.WORK / "redwood/trial"
base = (path / "no-ferry.sfc").read_bytes()
image = (path / "test.sfc").read_bytes()
args = dict(parent="7fa3b7783d4fe44c0b12c3c4c61d2c22285f4fd16eec39807c76198e18df4629",
            candidate="dfb1523e37c92166b6f4c46e321e0d446baa5103a188fdaf30129ef04454e1e6")
root = m.ROOT / "repeat"
m.record_join(root, base, image, **args)
print(m.write(root, base=base, **args)["routing"])
PY
python3 -B -m unittest discover -s tests -p test_myules_ferry.py
```
