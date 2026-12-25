# Thomas’s farewell in Sinon

[Compare the 14 Steam pages with the Japanese scene](../work/basil-sinon/index.html). The standalone study starts from the checked Saffron A cartridge. It covers B5E before Thomas walks to Myules, takes the ferry and enters Pidona.

## Dialogue and names

The six remaster records contain 14 pauses. The native event has 13. The final letter request spans two English pauses, so both English captures use the same Japanese reference frame in the gallery. No words or punctuation were changed. The event retains its original narrow and wide windows.

| Steam line | Native dialogue PC | English pages | Subject |
| --- | --- | --- | --- |
| 72290 | 3CD146 | 4 | Grandfather praises the hero and sends him to Pidona. |
| 72317 | 3CD1BF | 1 | Thomas accepts. |
| 72324 | 3CD1D4 | 4 | Grandfather asks him to find out what happened to Clemens’s daughter. |
| 72358 | 3CD261 | 1 | Thomas promises to help. |
| 72365 | 3CD277 | 1 | Grandfather describes Ludwig’s influence in Messina. |
| 72385 | 3CD2B0 | 3 | He explains the ferry route and asks for letters. |

The source check reconstructs the local Japanese bytes using `thomas_pidona.source()`. The character table supplies Thomas, and the place table supplies Pidona and Myules. The Thomas narrative at 100171 names Ludwig and Clemens. The English text mentions Clemens before Ludwig and Pidona before Myules where the Japanese sentences reverse that order. The native substitutions follow the English order. The extra Japanese repetition of Clemens is absent in Steam’s “I recall he had a daughter” sentence.

Nine live substitutions cover the current party leader, Pidona four times, Myules once, Clemens once and Ludwig twice. The pinned name bytes, return address and buffer length guard the default masks. The editable first name in “You've done well, Luna.” uses a five-pixel gap after the comma and finishes with the Steam period. The keyboard path for one or two letters carries the name into a second draw. All 33 rows match the Bold glyphs pixel for pixel for Luna and each of five edited-name checks.

## Controller and diagnostic evidence

The main comparison consists of two 137,415-frame Snes9x runs from power-on, without RAM edits. Both name the hero Luna on the keyboard. They use the same movement tape. The English run replaces the three-frame A press beginning at tick 113339 with two beginning at 113323 and 113347. Both retain the final press at 113369. The recorded movie advances as soon as practical for regression checks. Players can leave each page open for reading.

All 25,115 sampled ticks from 112300 through 137414 agree on event, map, hero position, event depth, RNG counter, clock and the 7E:F000–F4FF digest. The game keeps the original movement holds, including the 2B 40 before the letter request. Two groups of native skip commands before pauses 1 and 8 place the conversation back on the original handoff schedule. The 1,000-aurum command is at tick 113377, and both events return at 113379. Save-state checks confirm a solo Thomas with 2,120 aurums before B5E and 3,120 after it. Both routes reach 531.

There is a visible difference in this isolated overlay. The 7E:D800–EEFF actor region first differs at 131089 and differs on 6,326 samples. The final street screenshot shows pedestrians in different places. All eleven earlier control frames outside B5E match. The gallery includes both final screens. This comparison does not establish identical pedestrian movement on other input schedules or other builds.

Additional replays resume the same unmodified pre-event checkpoint.

* An identical-input pair keeps the Japanese A tap and also supplies the two English taps. Both reach the original grant and return ticks. The identical-input test ends at 114405 before the walking route.
* Replaying the original Japanese schedule on English alone needs the next regular A press at 113399. The event returns 30 ticks later at 113409. The full English route uses the adjusted two taps.
* Five assisted tests replace only the hero’s eight name bytes at tick 112300. They supply Thomas’s Japanese default, I, W, WW and WWWWWWWW. The raw name, caller and glyph checks cover every page of the conversation.
* An intermediate combined cave trial with parent `1ca9a48c` and the identical-input schedule reached the correct grant, then differed at Thomas’s Y position on 115609 and missed the onward Myules trigger. Its recordings remain in `castle-base` and `castle-joint`. Combined images with other timing changes need their own complete controller verification.

## Cartridge changes

The independent parent SHA-256 is `20b79fbe3bdb5ad5bb637c4f465c685d9175e5f9841a981a0932dfbc2a43b7af`. The isolated trial is `4c10a3ab372208e007d77f1197c138be1495805a7436db27fa24f3998b5ca428`. The script starts at 53:B360, has limit 53:B8E5 and adds 255 Latin markers. It leaves the active palace scripts at 53:7000–7FFF intact.

The upper marker dispatch takes the existing out-of-range branch at 5D:1008 through the unused trampoline at 5D:1030. B5E uses marker storage at 5D:3210–332F. The selector and marker sweeps cover all 3,072 slots and 229,379 samples, including 3,730 active bank 53 marks and 391 in bank 55. The reader, name tables and partial prefix use the guarded sections at 5D:3000–332F and 5D:3800–387F. The default name masks use parts of 5D:1D40–20FF, 5D:2230–245F and 5D:2470–28FF. Saffron’s 5D:3380–37FF allocation is untouched.

Use `joined(image)` after the castle overlay to pick up the chained default-name fallback. Use `event(image)` on the input to that join for the extra directory and marker record. The keyboard paths use the two existing fallback jumps at 5D:1A63 and 5D:1A97. `verify_probes` handles both high-bank marker maps.

## Local checks

Run `python3 -B -m unittest tests.test_basil_sinon` against the stored evidence. For fresh recordings use an empty work directory.

```python
from tools import basil_sinon as b
root = b.ROOT / "repeat"
b.record(root)
print(b.verify(root))
print(b.verify_standalone_probes(root))
print(b.gallery(root))
```
