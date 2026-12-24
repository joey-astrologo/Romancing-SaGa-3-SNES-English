"""Display-only name mapping and fixed timing on the creation profile."""
import struct
import unittest

from tools import creation_profile as profile, name_entry, party_names, regression as r


class CreationProfile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        parent=bytearray(r.rom_bytes())
        parent[profile.CALL:profile.CALL+3]=bytes.fromhex("20 50 29")
        reader=name_entry.assemble("player_names")
        parent[profile.ENTRY:profile.ENTRY+len(reader)]=reader
        code=name_entry.assemble("party_names")
        parent[party_names.CODE:party_names.CODE+len(code)]=code
        names=b"".join(name_entry.encode(name.ljust(8))for name in party_names.NAMES)
        parent[party_names.TABLE:party_names.TABLE+len(names)]=names
        cls.parent=bytes(parent)
        cls.trial=profile.apply(cls.parent)

    def test_profile_and_slot_paths(self):
        self.assertEqual([(a,len(d)) for a,d in profile.edits(self.parent)],
                         [(profile.ENTRY,67),(profile.ACTOR,6)])
        self.assertEqual(profile.ACTOR+6,party_names.CODE)
        self.assertEqual(self.parent[0x52A30:],self.trial[0x52A30:])
        self.assertEqual(self.trial[profile.ACTOR:party_names.CODE],bytes.fromhex("ad 00 f0 29 ff 00"))
        self.assertEqual(struct.unpack_from("<H",self.trial,0xffde)[0],sum(self.trial)&65535)
        self.assertEqual(self.trial[0x5297B:0x52993],self.parent[0x5297B:0x52993])

    def test_custom_and_slot_branches(self):
        code=self.trial[profile.ENTRY:profile.ENTRY+43]
        def target(pos):
            return pos+2+struct.unpack_from("b",code,pos+1)[0]
        self.assertEqual(code[:8],bytes.fromhex("08 ad 00 f3 c9 e6 b0 0b"))
        self.assertEqual(code[8:19],bytes.fromhex("24 75 24 75 c2 20 20 2a 2a 28 60"))
        self.assertEqual(code[target(6):target(41)],b"\xea"*5)
        self.assertEqual(code[target(41):target(41)+4],bytes.fromhex("28 4c 00 29"))
        self.assertEqual(code[target(39):target(39)+4],bytes.fromhex("28 4c 2d de"))
        self.assertEqual(code[32:39],bytes.fromhex("08 e2 20 a7 75 c9 e6"))

    def test_route_order(self):
        routes=profile.prompt.ROUTES
        self.assertEqual(tuple(party_names.NAMES[n] for n in profile.prompt.ACTORS[:-1]),routes[:-1])
        self.assertEqual(len(profile.SEEDS),8)
        self.assertEqual(profile.prompt.ACTORS[-1],7)

    def test_reject_overlaps_and_drift(self):
        for pos in (profile.ENTRY,profile.ACTOR,profile.CALL,profile.CALL-4,
                    party_names.TABLE,party_names.CODE,0x3D1480,0x3D14BF):
            modified=bytearray(self.parent)
            modified[pos]^=1
            with self.subTest(offset=pos),self.assertRaises(ValueError):
                profile.edits(modified)
