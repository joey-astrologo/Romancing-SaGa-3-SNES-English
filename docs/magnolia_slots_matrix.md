# Protected Magnolia spell regression

[Per-case timings](../work/magnolia_slots/more/matrix/results.json) · [Party positions](magnolia_slots_more.md)

The position trial `710a57c1` matches protected Magnolia `60e56b16` across 116 replay pairs. They cover all 42 announced spells, 57 casts and 128,510 samples of combat state and random cursor. Thomas’s ordinary Squall replay starts from power-on. The remaining 115 pairs use the same opening checkpoint with assisted spell lists. Several cases also grant MP and raise opposing HP to keep the encounter active. The recordings verify the matched observations through each fixture's cutoff. They do not establish that each assisted spell can be learned in this party.

Every outcome, cost, displayed title and command transfer matches. The title checks include three clear pixels before the exclamation point. The guarded comparison distinguishes frame alignment from CPU timing.

* 75 pairs match even at the observed clock and interrupt-scratch probes. The remaining 41 have one or more differences.
* Of eight action clock changes, the Water of Life return at C2:3817 is 622 master clocks later, on scanline 175 instead of 174 of frame 10572. The other seven retain their scanline.
* The command-only probes record 89 horizontal timing changes and 85 changes to the three interrupted-PC bytes in direct-page scratch. All other observed direct-page bytes and command registers match.
* The 64 brightness writes with timing differences stay within their original vertical blank scanlines and retain their values and blanking status. The largest difference is 28 master clocks.

The verifier checks the complete recorded differences against a pinned digest. This protects the previous build’s checks without relaxing the common verifier. Run `python3 -B -m unittest tests.test_magnolia_slots_matrix` with the private corpus available. `tools.magnolia_slots_matrix.verify()` rechecks the saved pairs. Use `capture(new_directory, workers=3)` followed by `report(new_directory)` to replay the assisted cases and reuse the matched cold boots.
