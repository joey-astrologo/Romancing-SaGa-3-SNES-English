"""Verify IDs independently of the order on the protagonist selection screen."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools import gain_alder, gain_alder_natural as g, gain_spruce, party_names


class NaturalSkill(unittest.TestCase):
    def test_actor_ids_and_battle_slots(self):
        rom = g.r.rom_bytes()
        japanese = ("a6a982ae50505050","85abae5050505050","8ca8505050505050",
                    "95e5a08e50505050","9ba9e5d950505050")
        names = ("Julian","Ellen","Sarah","Thomas","Khalid")
        for i,(raw,name) in enumerate(zip(japanese,names)):
            self.assertEqual(party_names.defaults(rom,i),bytes.fromhex(raw))
            self.assertEqual(gain_spruce.ACTORS[i],name)
            self.assertEqual(gain_alder.ACTORS[gain_alder.PARTY.index(i)],name)
        self.assertEqual(gain_alder.ACTORS[2],"Ellen")

    def test_committed_skill_and_hp(self):
        with TemporaryDirectory() as scratch:
            root = Path(scratch)
            actors = bytearray(640)
            actors[::128] = bytes((4,0,1,2,3))
            actors[0x16] = 170
            actors[256+0x26] = 1
            actors[256+0x35] = 0x40
            (root/"party.bin").write_bytes(actors)
            (root/"rates-2380.bin").write_bytes(b"\0\x32"+bytes(15))
            fields = bytearray(0x46A)
            fields[:640:128] = bytes(range(5))
            fields[0x322] = 10
            fields[128+0x26] = 1
            fields[512+0x16] = 170
            (root/"players.bin").write_bytes(fields)
            actors[0x16] = fields[512+0x16] = 176
            actors[256+0x26] = fields[128+0x26] = 2
            (root/"awards.bin").write_bytes(actors)
            for tick in (12581,12700,14000):
                (root/f"{tick}-field.bin").write_bytes(fields)
            g.outcome(root)
            fields[128+0x26] = 1
            (root/"14000-field.bin").write_bytes(fields)
            with self.assertRaisesRegex(ValueError,"committed"):
                g.outcome(root)
            actors[256+0x35] = 0x80
            (root/"party.bin").write_bytes(actors)
            with self.assertRaisesRegex(ValueError,"axe usage"):
                g.outcome(root)

    def test_observer_is_read_only(self):
        script = (g.r.TEST/"gain_alder_natural.lua").read_text()
        for call in ("emu.write","emu.setInput","emu.loadSavestate","emu.stop"):
            self.assertNotIn(call,script)
        self.assertIn("RS_COMPAT_OBSERVER",script)
