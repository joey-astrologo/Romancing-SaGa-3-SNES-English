# Verbatim Sinon tavern trial

[Compare the Mesen captures](../work/pilot-steam/index.html) · [Measurements](../work/pilot-steam/results.json) · [Installed wording audit](pilot-fidelity.md)

Both private experiments fit the four revised Steam English lines in the original windows with standard Bold. The Steam pause variant follows the source groups exactly. The SFC pause variant has the same wording and keeps the installed pause count and sentence grouping. Neither is timing-compatible with every recorded input. Both remain outside the playable build.

## Wording, layout and substitutions

| Steam ID | Printed rows in each Steam pause group | Widest row | Consequence |
|---|---|---:|---|
| 59803 | 2, then 3 | 111 / 144 px | Sarah’s name and comma still lead the first screen. The answer scrolls the question away. |
| 59818 | 3 | 84 / 144 px | The moving window advances automatically. The exact wording “Permit us run of your kitchen!” remains open for proofreading. |
| 59872 | 2, then 1, then 1 | 203 / 224 px | Steam omits Loanne. The SFC pause variant combines the last two rows into one stop. |
| 59891 | 2, then 3, then 1 | 191 / 224 px | Steam omits Julian’s name. The SFC pause variant shows 1, then 2, then 3 rows of new text. |

All widths include the outline. The unsplit question, follow-up and second kitchen sentence need 153, 266 and 160 pixels. The kitchen sequence now requires 11, 20 and 18 interpreter dispatches for its three groups, up from 9, 15 and 14. The existing Bold alphabet already includes the additional capital P. Apostrophes, question marks, the exclamation mark and both three-dot ellipses retain the Steam spelling and case.

**Two live insertions disappear.** The Japanese script and installed pilot include `3B 08` for Loanne in 59872 and `4A 00` for Julian in 59891. Steam English contains neither token. Both trials omit those two reads, so even a custom Julian name no longer appears in that reply. The stored player bytes still agree at the next event. The other six substitution sites remain, including Thomas’s conditional full name, both Ellen reads, Sarah’s name, Yarmouth and Myules. The original Tom branch and the live comma following a typed Sarah name still work. There is no added name or punctuation placeholder.

## Evidence

Ten Mesen runs compare a clean expanded Rowan control and six trial paths. The scripts replay controller inputs from power-on through frame 7300. The custom routes type eight capital As. The verifier matches the control dispatches outside the replacement spans, each new marker, newline and extra pause, saved return PCs and name buffers, 41 complete edited-screen white text masks including the moving window, and 33 earlier unchanged text masks. It checks both windows while the reply scrolls. The gallery shows the uncropped screenshots.

| Route | Trial pauses | Next event | Control frame | Trial frame |
|---|---|---|---:|---:|
| Julian | Both | `84C` | 6008 | 5948 |
| Julian, custom | Steam | `84C` | 6368 | 6308 |
| Sarah, custom | Both | `84B` | 5859 | 5863 |
| Thomas | Steam | `84B` | 5530 | 5534 |

The fixed input pattern presses A every 30 frames. Faster exits here reflect text lengths, omitted substitutions, removed padding and the times at which those presses land. Even some unchanged earlier windows open a frame later in the copied scene. The 60-frame Julian shift is specific to the replay. It does not predict how long a person will read. The other routes, unusual mixed-language names, post-tavern RNG, later gameplay and other emulators remain unverified.

## Placement and deployment

[The compiler](../tools/pilot_steam.py) accepts only expanded Rowan `885321eb…`. The original `FC:E400–E93C` event and adjacent Rowan data remain intact. A temporary direct entry at `41:2972` selects the new `42:5000` copy, 1,334 bytes with SFC pauses or 1,335 with Steam pauses. The [experimental fallback](../asm/pilot_steam.asm) at `42:5700` is reached from `41:583D`. It selects the private reader only for `84A` in the assigned bank and range, including first-level name returns. The private keyboard comma reader, pilot compositor and two-place table occupy sections up to `42:5E2F`. The original reader handles other events. The first 4 MiB change only at the expanded checksum.

For deployment, prefer the Steam pause layout if the two omissions are acceptable. Keep the private copy separate while retiming the input and battle checks. Verify all six entrances, custom punctuation, native-name fallback, exits and downstream RNG/drop sequences on the combined expansion. Recheck all selector and fallback paths before promoting a shared reader. An unchanged pause count alone did not restore the old timing.

```sh
python3 -B -m unittest tests.test_pilot_fidelity tests.test_pilot_steam
python3 -B -m tools.pilot_steam --capture --root work/pilot-steam-replay
python3 -B -m tools.pilot_steam --root work/pilot-steam-replay
```

The capture command uses temporary ROMs and requires fresh per-route output folders. The final command rechecks existing recordings and regenerates the local HTML and JSON. Omit `--root` to check the original gallery under `work/pilot-steam`. No patch or playable image is exported.
