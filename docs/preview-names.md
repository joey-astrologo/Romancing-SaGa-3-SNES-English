# Names preview

[Playable ROM](../build/latest-build/RS3-English-Names.sfc) · [IPS for Japanese Rev 1](../build/latest-build/RS3-JP-v1.1-to-English-Names.ips) · [Screenshot gallery](../work/names-preview.html)

Open **RS3-English-Names.sfc** or apply its IPS once to a clean, headerless Japanese Rev 1 ROM. Keep a separate save directory. The original cartridge and previous previews can display the new English name bytes as Japanese or stray marks. The other files in `build/latest-build` remain available for comparisons.

This partial translation combines [Commands](preview-commands.md) with the [English keyboard](name-entry.md), updated Save and Continue labels, proportional [battle headers](battle-names.md), [Tomahawk](tomahawk.md) and [“Guard Monika with your life.”](camp-guard.md) The 52 relocated scripts now include 100 translated passages beyond the original four-event pilot.

## Try it

- Choose Julian, the first man. Move down to the keyboard and use **B** to erase the whole default name. Press **A** to enter letters. Move up to the tabs and switch case with Left or Right. **Start** finishes the name. The first letter is capitalized. The limit is eight letters. Keeping a default name retains the Japanese bytes and the existing substitutions in English dialogue.
- Look at Julian’s turn in the first forest battle. His new name uses proportional Bold above Longsword. Try Ellen’s Tomahawk and look for the speech bubble. The technique list and help box also have English text. The help is a compact adaptation of the SFC description. The game draws the exclamation mark separately, leaving a small gap.
- Choose Sarah, the first woman, to see a custom name in the opening dialogue and later in the tavern. Compare [the fixed and proportional versions](../work/name-entry.html). Name entry, the profile and save menus keep their fixed high-resolution cells.
- Continue Julian’s route past Garuda. The camp scene keeps Monika’s original name lookup. The place reference on the earlier page (line 61108) is still Japanese.

## What was checked

The new [profile and slot code](../asm/player_names.asm) rejects attempts to append an English letter to the remaining Japanese default. The blue letter is a cursor preview. The actual name stays unchanged until all kana have been erased. Save and Continue read the eight bytes from the selected slot’s buffer. The [dialogue entry](../asm/player_dialogue.asm) runs after the game recognizes a WRAM string and leaves the original Japanese glyph loop intact.

In early tests, the profile code changed the horizontal screen position sampled by the game when it seeded random encounters. With the same controller inputs Julian and Khalid ran into extra fights. A shorter default-name check and timing adjustments restored the tested routes. These checks cover specific emulator schedules. They cannot guarantee identical random encounters across all inputs or hardware.

- Snes9x enters ABC as Julian, checks rejection of a mixed name and follows the game into combat. All 132 foreground pixels and the outline in his panel match Bold. A separate Mesen checkpoint exercises seven names from one letter to eight W’s. The widest case starts drawing one tick later and finishes on the original tick.
- Mesen checks six custom names in Sarah’s dialogue. The mixed-case example spans 50 pixels including its outline. The invitation draws the comma with the name. Other inline punctuation and scripted renaming remain open.
- Katarina saves to slot one as ABC. Commands creates a second save as あいう using the same inputs. Snes9x, bsnes and bsnes2014 Accuracy import both saves. The checks cover the name on Continue, the restored room, prompt and choices and unchanged 8 KiB SRAM. The Mesen post-load dialogue test redirects the script to the original name command. No save-to-battle route has been verified.
- The default save matrix adds nine writes and 27 reloads. Nine Mesen opening pairs and 36 libretro pairs cover the unchanged routes. The earlier three Japanese keyboard input cases remain on Commands. The English keyboard has separate controller tests.
- Four camp route comparisons cover 71,020 frame samples and 43 screen pairs. The added line takes two more draws before the input wait. Both Julian runs close that window on the original frame. Three assisted cases test the default name and two Japanese edits. The full scripted matrix also checks 49 routes and 1,174 English markers.

The first combined run reused the unchanged pilot and Japanese recordings from Commands for the opening and script comparisons. The Names cartridge ran all its scenarios afresh. The previous inventory and battle-effect sweeps remain on Commands. Default character labels in many menus, other skills, other save slots, later routes and hardware still need work.

In the first parallel Mesen recording, frame 1,771 of line 58455 lacked the end of “again.” Three independent replays with the same game and script traces showed the full line on frames 1,771–1,773. The runner now records this route separately and verifies all three frames. The cause of the initial partial image remains uncertain.

## Rebuild

Follow [the local setup](regression.md#run-locally). The [preview runner](../tools/names_preview.py) builds from local inputs. It writes both preview files only after the emulator comparisons pass. Use `--recheck "<run directory>"` to verify existing evidence.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B -m tools.names_preview --jobs 6 --preview
```

| File | SHA-256 |
| --- | --- |
| Names SFC | `fe17eff2683472a4dc5dc26c909220768b09126271082730547e8942428af189` |
| Names IPS | `c3e2d8b6208d42131397787753a81ff2c05933d82ffa91605375b013f79f1f0f` |
