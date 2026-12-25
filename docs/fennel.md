# Fennel verification

[Eight-batch progress](../work/fennel/progress.html) · [Before and after](../work/fennel/fixed/index.html) · [Story tracker](../work/story-map/fennel/index.html) · [Measurements](../work/fennel/fixed/results.json) · [FXPak Pro checklist](hardware-fennel.md)

The private 8 MiB trial has SHA-256 `e7474956ecb4d4b57fc16c3175906c1c7c62510bf5c813fc500f00d174563317`. The 4 MiB Juniper Events ROM and IPS remain the standard preview. The expanded cartridge has separate storage in work/fennel-hardware.

## Loanne

[The bedroom](fennel-route.md) adds 16 Steam records to event 842. The source checker keeps Steam’s words and pause groups. Both routes see nine records across 16 screens. Katarina stays for seven further records across eight screens. Each route needs four more manual advances. The four-tick button pulses belong to the test controller. The maid’s first question uses the original automatic hold of about 1.1 seconds. Reading comfort still needs review.

The ten replays check 200 page captures, 780 visible rows including retained text, 90 name calls and 75 five-pixel joins. Two use only controller input from reset. Eight temporarily change the spelling in memory. All 57 later reference pictures on the two controller routes agree. An intermediate fireplace animation can be in a different phase.

The tracker now has 428 distinct Steam entries in 145 scripts. Across eight opening routes, 83 of 154 visited scripts have some English. A visited script can be a transition without words, and a translated script can have other branches in Japanese. The 1,420 remaining possible matches are investigation leads. These counts cannot support a whole-game completion percentage.

## Battle

[Throne room commands](fennel-rows.md) cover 13 positions for ten titles in 15 menu appearances. All 403 changed video samples out of 11,137 stay inside the command panels. [Mastery notices](fennel-mastery.md) add Shadow Weave, Lightspeed and Blunt Strike. Their 127 changed frames stay in the notification area. Other positions, wards and skills still need testing.

The first combined experiment skipped a narrow spell handler. Rejoining the original width logic fixes the transfer. The [spell suite](../work/fennel/fixed/spells/index.html) checks 121 recordings, including assisted list and MP cases. All 140,260 sampled battle states agree. Fourteen titles are centered under the approved ten-pixel rule. Twenty-eight keep their original placement.

Compared with Dill, 28 of 125,830 brightness writes move by at most 32 master clocks within the same vertical blank scanlines. All frames, scanlines, values and ordering agree. Five recordings have a difference at direct-page offset FA. The interrupted return address is saved by FE:A040 at 09FA. The changed low byte is the only direct-page difference. Three command logs and two draw logs differ in timestamps alone. One of the latter is a sixth case with no brightness difference. [The verifier](../tools/fennel_spells.py) pins the exact differences and compares all six cases on Dill, story only, story plus command rows, and full Fennel. Story alone reproduces Dill. Adding command rows reproduces Fennel. Earlier comparisons on the gallery page use Beech as their reference.

## Routes and saves

Thomas’s 137,415-frame run reaches the Pidona Jewel with 13 victories and 2,620 aurums. The Castle Leonid guest test includes an 80,100-frame controller route. The Myules replay uses different A presses in the palace. For 25,299 samples beginning at tick 9,401, the only differing work RAM bytes on the clue route are nine bytes in a ten-byte range beyond the active palette queue. All 360 paired forest exit trials agree on encounter timing.

Two known differences have specific regression checks.

- On Ellen’s route a transition can be one frame later. The keyboard tests check the party, clock and inputs, including the exact positions of the shift. The [Knee Split follow-up](../work/fennel-mastery/knee/index.html) restores the timing in both recorded openings. It remains a separate trial.
- [Monika with eight Ws](../work/fennel-rows/wide/endpoints/index.html) can avoid a later roaming encounter. The sampled random state at 000A first differs at frame 26,522. Party, inventory, flags, play clock and battle counter agree through 34,987. Dill enters battle while Fennel stays by the gate. Replaying the bedroom changes alone reproduces Fennel. The randomization routine is unchanged. These are specific recorded outcomes.

The save suite covers nine writes, 27 reloads, six player imports, 24 alias imports and three additional cold saves and restarts. Fennel still needs physical testing. Rowan’s earlier FXPak Pro result applies to that build.

## Recheck

Run from the project root with the private recordings, Steam database, Japanese game, assembler and emulator cores available.

```sh
python3 -B -m tools.fennel_preview --stage
python3 -B -m unittest tests/test_fennel*.py tests/test_dill*.py tests/test_sage*.py tests/test_chestnut_spells.py
```

The staging command rebuilds all three images in memory, validates recorded evidence and writes the separate private test image only if absent. It refuses a different existing file. For fresh recordings use empty output folders, the component instructions above, tools.fennel.record and tools.fennel_spells.record. The independent controls for Ellen and Monika are in tools.fennel_ellen and tools.fennel_wide.
