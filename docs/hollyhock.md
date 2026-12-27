# Hollyhock · Zweig tournament

[Side by side](../work/hollyhock/index.html) · [Checks](../work/hollyhock/verified.json) · [Tests](../work/hollyhock/tests.log)

## Names and formation

Each of the 16 eight-byte entries at FD:5960 matches the Japanese Steam name at the corresponding ID. Slots 0 and 10 share a spelling and have separate English names. The bracket copies Bold tiles into the existing transfer lanes after the clear at C5:CAAD. Reserve the routine at 59:9880, the directory at 59:98C0 and the tiles allocated by tools.bracket.layout. Keep the Oxalis reservations too.

The first fight selects formation slot 15 at FD:0096. It uses the Redwood short list reader at C2:E66E without a party-size heading. Reserve the directory and delay entries at 5A:7496 and 5A:7696 and the 88-pixel packet at 5A:CD40–CE9F. The original Japanese data and other formation entries stay intact.

## Evidence and limits

The saved gate replay used the same input from tick 29,480 on both cartridges. All 1,206 recorded input and state samples agreed on the tracked fields, including the transition. The same twelve teams were drawn. Outside the team buffer the final RAM differences were three scratch bytes and four stack bytes. The registration dialogue remains in Japanese for Phase 5.

Four assisted Mesen runs jump to the bracket. One uses the native draw. One forces the remaining teams into view. Both accept A at 1,651 and reach the first battle at 1,667. Two more force winner panels to show the party and an opponent. Across the gate and assisted runs, 212 visible labels and four formation redraws passed. These tests cover presentation and controls. Playing through the tournament and checking victory conditions remain for Phase 7.

At frame 1,350 of the ordinary draw, Julian’s walking pose differs from Oxalis. The new pose matches frame 1,200 and the later pose matches again at 1,645. At 2,250 after the forced opponent win, 241 hall pixels differ by one palette step. The frame matches the earlier player-win capture byte for byte. The event requests and button timings match in both comparisons.

Run the focused checks with `python3 -B -m unittest tests.test_bracket tests.test_prologue tests.test_battle_streak tests.test_redwood_formations`. Stage from Oxalis with `python3 -B -m tools.hollyhock`.
