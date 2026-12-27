# Camellia · Commander Mode

[Gallery](../work/camellia/index.html) · [Checks and hashes](../work/camellia/verified.json) · [13 tests](../work/camellia/tests.log) · [Compiler](../tools/commander.py) · [Reader](../asm/commander.asm)

The private build adds the Commander Mode title, Formation Skill and Backpack headings, seven strategy options and the Strategy heading. Steam system 245–247, 253 and 261–267 supply those names. Strategy drops the command legend’s full stop. The 26 named formation slots share the field menu wording. The battle list reuses the existing 64 formation skill records and the item notification data for all 256 item slots. These are renderer capacities. Several entries share names and the game limits which can actually be selected.

The original strategy panel had five cells. Eight cells leave room for Concentrated Offense. The Backpack quantity stays in the native counter path. The title and order paths in the field and in combat are separate. The Flee shortcut formerly missed rows beyond the fifth. The seventh strategy row now restores Power Offense after B.

The first assisted fight changed bit 5 of the second combatant’s status at 7E:2087. Drawing the menu faster gave the random cursor two extra ticks and a formation redraw added another two. Restoring the per-row drawing costs corrected both. A second issue arose when canceling Flee on formation zero. The caller reads the zero flag from the original routine’s last register load. Restoring that load reinstated the same return to play. Both cases have regression recordings.

The [forest driver](../tests/mesen/commander.lua) sets the Commander Mode flag. Two lists also use test selections. Ten input sequences compare 134 party, command and combat snapshots, the random cursor, action returns and observed writes at 7E:2087. The [field driver](../tests/mesen/commander_title.lua) supplies a six-member reserve setup and the display flag. Seventy-two rendered labels pass the ink checks, including a dimmed Fusion spell. Separate ordinary Flee and spear checks matched 1,060 state samples and every sampled video block. The fixture changes stay outside the staged ROM and IPS. Natural entry and late-game combinations remain for Phase 7.

Run `python3 -B -m unittest tests.test_commander tests.test_battle_lines tests.test_battle_lists` to check these results and `python3 -B -m tools.camellia` to reconstruct and verify the private pair.
