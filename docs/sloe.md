# Sloe · Ending and map triggers

[Ship comparisons with ending spoilers](../work/sloe/index.html) · [Trigger references and frames](../work/sloe/verified.json) · [Tests](../work/sloe/tests.log)

Damson is unchanged. Both final battle scripts A22 and A24 retain battle FE, the original flag test, A25 and the transfer to AE4. Its protagonist selector AF2, stage recital B1B and movement sequences still connect. The installed script checks verify 23 [Abyss](thistle.md) and 76 [epilogue](snowberry.md) records, plus the [Citron](citron.md) routines for the final names and statistics.

## Ship and credits

The [Mesen fixture](../tests/mesen/ending_ship.lua) redirects Julian’s first event to the closing part of AE4 at FC:B09A and seeds five guest slots. The ship, camera motions, status calls, waits and credits run from the cartridge. Japanese v1.1 and Damson make the same 132 event requests. All six movement commands reach their expected event on the next frame. Each of eight panels looks up the same party record and invokes the fourteen row scripts in the original order. The two special panels use stock names in this fixture. Their sample values share the same party slot.

The lettering matches all 4,871 white pixels on the English panels, including the numbers. The first translated staff card matches the Citron reference. It starts 30 frames earlier in English. The cards are automatic. Full progression from a save, earned values, other parties, music timing and the final battle remain for Phase 7.

## Indirect references

[The scanner](../tools/field_triggers.py) reads the 640 movement offsets at F8:0000 and walks 3,782 command boundaries through F8:FF43. It checks the sizes against the handler table at C0:70AA, local jumps and movement transfers. Orders 09 and 41 supply the queued command and actor interaction respectively. The first byte identifies the command family. Only families 00–0B select field scripts. Twenty-eight calls lead to field scripts. The six ending orders 274–279 launch AE6, AE8, AEA, AEC, AEE and AF0. AF0 then transfers to AF1. The last two directory entries share the FF44 boundary, already occupied by skill data. No movement transfer to either was found. This check does not exhaust arbitrary dynamic movement IDs.

The map loader at C0:3E85 reads the zone list after the actors. Type 8 carries a little-endian field command. C0:A9BE passes it to the command queue. Sixteen such zones and the movement calls together have 41 distinct targets. Fourteen targets use original scripts. Following their original calls until the first selected replacement reaches 41 native scripts on Damson. Only 572 has literal text, reached from movement 039 through 56A. The same check on [Loquat](loquat.md) reaches 38 native scripts and no native lettering. This measures static calls, including conditional branches, and stops at the English selector. Separate checks cover [branches inside replacements](loquat.md).

Run `python3 -B -m tools.sloe` and `python3 -B -m unittest tests.test_sloe tests.test_citron tests.test_damson tests.test_epilogue tests.test_staff_roll`. Existing captures are reused.
