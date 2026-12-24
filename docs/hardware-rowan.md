# Rowan on SNES and FXPak Pro

[Standard 4 MiB](../build/latest-build/RS3-English-Rowan.sfc) · [Adjusted 8 MiB](../work/rowan-hardware/RS3-Rowan-ExHiROM-Aligned.sfc) · [Standard checksums](preview-rowan.md)

**Hardware result · December 24, 2026.** The tester confirmed the aligned 8 MiB file on an SNES or Super Famicom with an FXPak Pro. Julian’s dialogue, Status and battle looked good, and Continue worked after powering off. Some untranslated item and skill descriptions remain. Console revision, region, firmware, the exact stopping point and a separate standard 4 MiB hardware run are unconfirmed.

The tester found Japanese characters while deleting a default name and broken Male, Female and Gender labels after backing out of the keyboard. Both issues were reproduced independently of expansion. [Review the corrections](../work/creation-delete/index.html) or use the [separately named 8 MiB retest](../work/rowan-hardware/RS3-Rowan-ExHiROM-Names.sfc). This retest changes only those handlers and checksums. It passed emulator checks. A physical run of the corrections remains open. SHA-256 is `3aa994d5fd8a7b2f3dc3686868b5a045e8731671669ff95f8f0dc2c37a39f6d6`.

## Original comparison

The two private files contain the same translation. The 8 MiB experiment exercises relocated scripts, live names and graphics in ExHiROM. Use the file ending in **Aligned.sfc** for the 8 MiB test. The earlier 885321eb file remains a timing control. [See the forest comparison](juniper-drop.md). No specific random drop is required on a manual run.

Use distinct filenames and fresh save files. Back up existing saves. For each run, start from power on with cheats, enhancements and save states disabled. If something fails, keep the saves, record which file and screen failed and stop that run.

1. Cold boot the 4 MiB file. Open both character rosters. Check names and ages. Choose Julian with Start and look for readable profile labels.
2. Enter Sinon Forest and finish the first battle. Watch the sprites, Faye and Lobo if they attack, growth messages and the return to the field. Look for flicker or missing tiles. Check Equipment and cycle back to Julian.
3. After Garuda, reach the supplies at camp. Check the name in Monika’s response and advance until control returns. The later dialogue can be Japanese.
4. Save to an unused slot at the first opportunity. Wait for the save to finish and allow the flash cartridge to write its save file. Restart, reload and verify the hero, party, items and location.
5. Repeat with the separately named 8 MiB file. If time permits, repeat with a custom name such as JulianA to check the name field and dialogue.

Please report the console model and region, cartridge model and firmware, the last step reached with each file and whether cold reload worked. A photo or short recording is helpful for a display problem. No ROM upload is needed.

The upper-bank test SHA-256 is `e352afb9f601893d6c754b67aad73c31d08127a99c79f92950f60dad55c48e12`. The [expansion notes](rowan-expansion.md) explain what moves. The later war council test is separate.
