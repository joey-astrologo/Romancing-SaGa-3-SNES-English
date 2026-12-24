# Spruce on SNES and FXPak Pro

**Historical reference only.** Please skip this build for play and hardware testing. The [Rowan audit](rowan-recovery.md) found conflicts with native graphics and battle data.

**Hardware results pending.** The [4 MiB playtest](../build/latest-build/RS3-English-Spruce.sfc) and the [8 MiB test cartridge](../work/spruce-hardware/RS3-Spruce-ExHiROM.sfc) have identical translations. The 8 MiB image uses ExHiROM. It tests access to the upper banks before more scripts go there. The standard IPS makes only the 4 MiB build.

Use fresh, separate save files. Keep the distinct filenames and back up existing saves before testing. Leave cheats, save states and enhancements off for the comparison. If a step fails, record the screen and stop that run. Preserve the saves so the issue can be reproduced.

## Short pass on both files

1. Cold boot with the 4 MiB file. Check [both character rosters](../work/spruce-digits.html) for intact names, age digits and year labels. Choose Julian and keep his default name with Start.
2. Follow Julian into the first forest fight. Compare [Faye and Lobo](../work/spruce-preview.html#actors) if they attack. Check for missing letters, flicker or stray tiles on the map after battle. Rewards can vary.
3. At the war camp, look for [Julian’s question](../work/spruce-preview.html#camp). Advance beyond it into the next Japanese line. A freeze here is particularly important to report. Continue until control returns.
4. Save to an unused slot when the game permits. Allow the cartridge to finish saving, return to the flash cartridge menu and confirm save backup before powering down. Restart, load the same slot and check party, names, location and inventory.
5. Repeat with the 8 MiB file and its own save. Note the first difference, if any. The cartridge sizes need separate results even if the symptoms match.

## When convenient

Check both of Katarina’s room choices from separate starts and open the business interface if available. The [pilot routes](playtest.md) give directions. A short hardware pass covers only those scenes. Later validation still needs an end-to-end playthrough and representative checks of other protagonists.

Please record the console model and region, FXPak Pro firmware, which ROM you booted, the last successful checkpoint and any photo or short video of a fault. A report of a black screen or a refusal to load is useful even without a screenshot.

Rebuild the private test from verified evidence with `python3 -B -m tools.spruce_preview --recheck work/spruce3 --hardware-test`. The first 12 SHA-256 digits are `0d7527efecce` for the standard image and `d507c51a61fa` for the expanded experiment.
