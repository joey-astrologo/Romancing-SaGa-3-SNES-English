# The Myules cage

[Compare all eight replies](../work/tarragon-show/ordered/index.html) or [view the Coriander check](../work/tarragon-show/coriander/index.html). These are private Snes9x captures. The two paired trials leave existing builds and scripts untouched.

## Route and limits

The test starts from the saved inn approach at tick 19725. It uses the same two quest flag settings as the approved Show of Wonders inn test at tick 20504. The entire trace through 21949 matches that test. The proof covers the nighttime rescue and return to town. How the player first earns the inn flags remains outside this replay.

After “Let's go!” the controller walks north past both red tents and enters the blue tent at 22225. Standing directly below the cage and pressing A did nothing. Approaching from its left at map 1FB, x224 y136 and pressing A at 22529 triggers the release. The fairy flies away. The reply closes after a single A press, and the party is back on 1FA at 23146. All inputs from the choice onward are ordinary controller inputs on Katarina's walk.

For the other seven reactions the test restores the same cage approach and temporarily changes the low speaker ID at F4BE before pressing A. It restores Katarina during the wait. These checks exercise all real dialogue paths with her party and sprite. They do not assert that seven other heroes have independently traveled to Myules.

## Source and script

Steam record 18644, label `circs30`, provides eight different English replies. The SFC text starts at FC:56BE in event 902, calls BC5 and returns for the final punctuation. BC5 branches to BC6 for Khalid. The source test encodes the Japanese for each speaker and checks those exact SFC fragments. It separately checks all eight English versions, including Julian’s quotation marks and Monika’s paragraph break. The game maps roles 6 and 7 to Katarina and Monika respectively, in the opposite order from the corresponding Steam cells.

The English scripts retain the native small window, cage movement, role selection using A9, Khalid's BC6 transfer, return actions and implicit final wait. The nested scripts now hold complete English sentences. No assembly or new glyphs are needed. Each visible reply uses two or three rows. The maximum line is 104 pixels. Pixel tests compare the entire text area against Bold at x40, y95 with a 16-pixel row step.

| Event | Start | Exclusive end |
| --- | --- | --- |
| 902 | 53:D468 | 53:D495 |
| BC5 | 53:D496 | 53:D68E |
| BC6 | 53:D68F | 53:D6BA |

The trial checks the existing 413 end and source mirrors, verifies empty slots and scans for overlapping scripts and long references. It stops before D6FF because a potential reference appears in the original data. The high marker bytes occupy 67:A96D–A9BE. The comparison at 67:A205 already uses the upper bound at 67:A50A, now D6BA. The adjacent rescue name bound 67:A50C and future 847 area beginning at 53:D700 stay intact. Mesen compares all 3,072 directory lookups and the 229,379-byte dispatch probe with the matching parent. Only the three slots and 107 new markers change.

## Timing and controls

Moving the shared Japanese prefix inside the speaker dispatch starts BC5 seven ticks earlier. The branch order compensates for the drawing time on six roles. Every input, activity bit, map, position, RNG sample and final party state agrees in the two main comparisons. At the ordinary press all eight windows close at 22945. Every paired picture outside the reply is unchanged.

| Speaker | Japanese end cursor | English end cursor | First accepted one-tick A in the extra check |
| --- | ---: | ---: | --- |
| Julian | 22858 | 22863 | 22859 → 22864 |
| Thomas | 22859 | 22859 | |
| Mikhail | 22859 | 22859 | |
| Khalid | 22856 | 22856 | |
| Sarah | 22860 | 22860 | |
| Ellen | 22860 | 22860 | |
| Katarina | 22860 | 22860 | 22861 → 22861 |
| Monika | 22860 | 22862 | 22861 → 22863 |

On the isolated pair, 18 short tests press A once just before, on or just after reaching the end cursor, then repeat the normal input. Both versions wait for the normal press in the first two cases. The third case closes the window six ticks after that early press. Julian and Monika reach the wait five and two ticks later. The only transient differences in the F000–F4FF snapshots for these longer replies are F4B8 changing from F0 to 20 and F490 from 10 to 00 later by those same amounts. The flag writes complete by the wait.

## Reproduction

Run `python3 -B -m unittest tests.test_tarragon_show` for source, overlay and recorded proof checks. Fresh local evidence needs the inn checkpoint, original route records and matching Mesen parent probes. Use a new folder for every run.

```python
from tools import tarragon_show as c, tarragon_show_check as q, coriander

for name, base, reference in (
    ('fresh', c.t.images()[2], c.t.ROOT/'members'),
    ('fresh-joined', coriander.read(), coriander.FINAL),
):
    folder = c.ROOT / name
    trial = c.build(base)
    q.record(folder, base, trial)
    report = q.verify(folder, base, trial, reference=reference)
    if name == 'fresh':
        q.edge(folder, base, trial)
        report['edges'] = q.verify_edges(folder, base, trial)
    q.gallery(folder, report)
```

| Parent | Trial SHA-256 |
| --- | --- |
| Tarragon plus approved Myules, 4ad0d2d4 | `bfaf8ec37b99661dbdc49e9403af1ed151644f62783fc662e403ec0c45e4667c` |
| Coriander, a9f00690 | `a96601e8aa284019d4a9c9eb2de746a2693199719f1bbb6d7889aa0699e4c999` |
