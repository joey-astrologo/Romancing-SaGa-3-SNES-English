# Arnica · Army matchup

[Gallery](../work/arnica/index.html) · [Image hashes](../work/arnica/verified.json) · [18 tests](../work/arnica/combined.log) · [Renderer](../tools/army_match.py) · [Verification](../tools/arnica.py)

Battle 235 at FD:D795 supplies the two sides. The $3C, $2B and $31 commands still fetch the captains, formations and troop totals from the original game. The English version takes Soldiers from Steam battle 235 and the names from the indexed Unity r3npcname asset. This preserves distinctions such as Crux and Clarks. The SFC sentinel at FA:B226 is translated as Leaderless.

The 30 army setups indexed by EF:C756 select 29 opposing commanders. The game reads the group count and steps over the two-byte group records to find the opposing commander. The renderer covers the eight protagonist slots and slots 48–95. Steam event references to adrcoml include Khalid and Mikhail, the two detachments, the castle defense commander, Yang Fan, Xiang Yu and the mercenary battles. The roster check does not claim every possible team appears in normal play.

The shared C3:0F73 hook clears the same scratch bytes as the previous loop. Unrolling those stores makes room for the name and number checks. The player name reuses the Bold letter shifts from the earlier award. Each of two nested calls to $3C and $31 has a distinct saved script position. The bank 66 lookup also checks the source page. Names outside the roster retain the original drawing path. The saved game, random calculation and battle messages in FD remain untouched.

The first translated matchup changed the random cursor and the troop positions after the panel closed. An intermediate trial also left a stray digit on a zero count. The final replay agrees on 8,907 samples of the text cursor, party, random cursor and the army region 7F:6C00–C7FF. Positions in the two later captures match as well. The 74 assisted screens and separate zero case test all amounts from 0 through 9,900 by hundreds. They cover 17 typed names and all eight protagonist defaults. Forty non-army IDs forced into the panel serve as unchanged controls, including two names that previously clipped in experiments. The earlier formation and award replays match all 13,461 samples and 30 pictures.

These are Snes9x fixtures from a retained battle state. They do not cover the complete campaign or all army notices. Natural recruitment, late battles and cross-emulator validation remain for Phase 7.
