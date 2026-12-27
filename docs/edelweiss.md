# Edelweiss · World map destinations

[Gallery and full directory](../work/edelweiss/index.html) · [Cartridge verification](../work/edelweiss/verified.json) · [Tests](../work/edelweiss/tests.log)

Use Edelweiss or later for the eastern map. The earlier Grove star graphics occupied the FF terminator at F9:99E8. The map parser at C3:38A7 walks twelve-byte records until that byte, so earlier builds could read past the two cities and two exits. The [repair](../tools/world_map.py) shifts all 1,120 star bytes one position and changes the source of the indexed read at E6:E2EC. The last read still masks off the high byte. The Maple code at F9:9E49 is unchanged. The original map data through the final sentinel now matches Japanese v1.1.

## Destination rendering

F9:0040 holds 27 pointers to 20 lists. The 64 named markers refer to 52 different IDs in the same FD:1DC0 table as the party and file menus. The names come from the paired Steam place records. The remaster’s separate 17 region headings do not appear in this reader. Unnamed exits retain FF. The [local routine](../asm/world_map.asm) at C3:3EAC replaces only the cursor label path. It uses precomposed Bold tiles and the existing C3:0705 and C3:0857 transfers. Reserve 79:0300–077F and the tile ranges in tools.world_map.layout.

The initial English trial saved a busy frame each time it drew Loanne or Myules. Holding Left moved the cursor from 136 to 100 instead of 103. A wait based on original character count and new tile count restores the timing without extra input reads. The failing trial remains a negative regression case.

## Evidence and limits

- The Loanne controller replay resumes from a Hollyhock checkpoint before the palace exit. It includes the gate refusal, a second map visit and arrival in Myules. All 1,255 recorded event, input, party, position and play clock samples agree. Six cursor samples match, including x=103 after moving west. The gate, town transition and arrival images match.
- Two assisted Snes9x checks change the starting map and enable the two eastern destinations. Each compares 370 samples against the repaired Japanese reader. Both finish with four entries. A separate assisted run uses the 64 actual marker coordinates and sizes against a common background. All 1,024 samples agree. The checks compare transfer buffers, white text, black outlines and surrounding graphics. The assists run outside the playable image.
- The Mesen character setup replay checks all five stars, all nine weapon options, wrapping and returning to the previous menu. The 22 images and the selection trace match Hollyhock.
- Full travel routes, the natural unlocking of the eastern cities and hardware checks remain for Phase 7. The map tests cover cursor labels. They do not measure story coverage or prove that every other map presentation has English.

Run `python3 -B -m unittest tests.test_world_map tests.test_bracket tests.test_checkpoint` and `python3 -B -m tools.edelweiss` to verify the retained evidence and stage from Hollyhock.
