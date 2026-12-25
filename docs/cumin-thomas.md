# Thomas and Julian in Loanne

[Before and after](../work/cumin-thomas/paired/index.html) · [Recorded cases](../work/cumin-thomas/paired/results.json) · [Shared announcement](chervil-julian.md)

This private study builds on [Cumin](cumin.md). Its SHA-256 is `4e663a35e2caff346e5f2008061b3c488f47c21da8077aa0c5fb9e2345164608`. These two records remain outside the playable build and Cumin’s counts.

## Source and rendering

The Japanese records for Steam lines 50361 and 50382 match the original bytes at FB:312C and FB:317D. The English keeps the Steam words and four manual stops in Thomas’s lower box. Julian’s live-name response is the fifth manual stop. The original speaker changes, call to 491 and departure sequence remain in place.

Event 489 uses 53:D700–D882. It extends the existing palace marker table with 71 block starts. On return from 491 the name reader checks the depth-one caller limit and the return address, followed by the live name bytes. The normal path renders the town and Thomas from their native substitutions. For a keyboard name, the palace renderer draws the whole name and the three periods on the same line. A single W and its punctuation already need more than one 16-pixel cell.

## Evidence and limitations

The controller recording for Khalid matches Cumin through the palace and the table, including every recorded field row, screenshot and checkpoint. To see the Thomas exchange, the test uses that table checkpoint, selects Thomas’s speaker flags and supplies his player ID and name. It restores the speaker flags as soon as the common greeting begins. This is a display and branch test. We still need an ordinary controller visit from Thomas’s opening.

- Sixteen pairs cover the default, seven typed names and two input schedules. The test compares all 176 English windows with the Bold font. The complete exchange includes both speakers and the original announcement.
- Both builds accept every advance press. The party data, flags, random cursor and movement agree. The scene returns control at 80,724 or 81,249. In the two typed Thomas tests, 45 pixels at the fire and shelf differ on the final frame. The other fourteen final pictures match.
- Two independent 3,072-entry selector readings differ only at 489. The full marker readings differ at the 71 intended positions.
- The Mesen sweep tests 6,181 prior cases. Three synthetic 491 limit misses take a longer fallback and retain the original destination and registers. The other 6,178 cases match through the clock. The two new name calls succeed and twelve malformed variations are rejected. An initial mixed probe placed the longer misses before existing hits, shifting some later measurements by a 40-clock refresh interval. The second sweep puts the three synthetic misses last on both images. Both recordings are retained.

Recheck with `python3 -B -m tools.cumin_thomas_check` and `python3 -B -m unittest tests.test_cumin_thomas`. To regenerate fresh evidence in a separate workspace after the Cumin comparisons, run `python3 -B -c 'from tools.cumin_thomas_check import record; record()'` first.
